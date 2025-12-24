#!/usr/bin/env bash
set -e

echo "=== Kasparro ECS Fargate Deployment ==="

AWS_REGION=${AWS_REGION}
ACCOUNT_ID=${AWS_ACCOUNT_ID}
ECR_REPO=${ECR_REPO}
CLUSTER=${CLUSTER_NAME}
SERVICE=${SERVICE_NAME}
TASK_FAMILY=${TASK_FAMILY}

IMAGE_URI=$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO:latest

echo "1. Create ECR repo (if not exists)"
aws ecr describe-repositories --repository-names $ECR_REPO --region $AWS_REGION >/dev/null 2>&1 || aws ecr create-repository --repository-name $ECR_REPO --region $AWS_REGION

echo "2. Build & push Docker image"
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
docker build -t $ECR_REPO .
docker tag $ECR_REPO:latest $IMAGE_URI
docker push $IMAGE_URI

echo "3. Create ECS cluster (if not exists)"
aws ecs describe-clusters --clusters $CLUSTER --region $AWS_REGION | grep ACTIVE >/dev/null 2>&1 || aws ecs create-cluster --cluster-name $CLUSTER --region $AWS_REGION

echo "4. Register task definition"
TASK_DEF=$(cat <<EOF
{
  "family": "$TASK_FAMILY",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::$ACCOUNT_ID:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "api",
      "image": "$IMAGE_URI",
      "essential": true,
      "portMappings": [{ "containerPort": 8000, "protocol": "tcp" }],
      "environment": [{ "name": "DATABASE_URL", "value": "$DATABASE_URL" }],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/kasparro",
          "awslogs-region": "$AWS_REGION",
          "awslogs-stream-prefix": "api"
        }
      }
    }
  ]
}
EOF
)
aws ecs register-task-definition --region $AWS_REGION --cli-input-json "$TASK_DEF"

echo "5. Create ALB + Target Group"
VPC_ID=$(aws ec2 describe-vpcs --query 'Vpcs[0].VpcId' --output text)
SUBNETS=$(aws ec2 describe-subnets --query 'Subnets[].SubnetId' --output text)

ALB_ARN=$(aws elbv2 create-load-balancer --name kasparro-alb --subnets $SUBNETS --scheme internet-facing --type application --query 'LoadBalancers[0].LoadBalancerArn' --output text)
TG_ARN=$(aws elbv2 create-target-group --name kasparro-tg --protocol HTTP --port 8000 --vpc-id $VPC_ID --target-type ip --query 'TargetGroups[0].TargetGroupArn' --output text)

aws elbv2 create-listener --load-balancer-arn $ALB_ARN --protocol HTTP --port 80 --default-actions Type=forward,TargetGroupArn=$TG_ARN

echo "6. Create ECS Service"
aws ecs create-service --cluster $CLUSTER --service-name $SERVICE --task-definition $TASK_FAMILY --desired-count 1 --launch-type FARGATE --network-configuration "awsvpcConfiguration={subnets=[$SUBNETS],assignPublicIp=ENABLED}" --load-balancers "targetGroupArn=$TG_ARN,containerName=api,containerPort=8000"

echo "7. Schedule ETL every 15 minutes (EventBridge)"
aws events put-rule --name kasparro-etl-cron --schedule-expression "rate(15 minutes)"

echo "DEPLOYMENT COMPLETE"
echo "Check ALB DNS in AWS Console"
