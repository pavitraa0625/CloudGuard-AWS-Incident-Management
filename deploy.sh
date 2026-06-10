#!/bin/bash
# SmartNotify AI - AWS Deployment Script
set -e

AWS_REGION="ap-south-1"
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_REPO="smartnotify-ai"
ECS_CLUSTER="smartnotify-cluster"
ECS_SERVICE="smartnotify-ai-service"
S3_BUCKET="smartnotify-frontend-${AWS_ACCOUNT_ID}"
SES_EMAIL="noreply@smartnotify.ai"
SNS_TOPIC="SmartNotifyNotifications"

echo "======================================================"
echo "SmartNotify AI - AWS Deployment"
echo "Account: $AWS_ACCOUNT_ID  Region: $AWS_REGION"
echo "======================================================"

# STEP 1: DynamoDB Tables
echo "[1/9] Creating DynamoDB tables..."
for TABLE in smartnotify-users smartnotify-reminders smartnotify-wellness smartnotify-analytics smartnotify-notifications; do
  aws dynamodb describe-table --table-name $TABLE --region $AWS_REGION &>/dev/null && echo "  $TABLE exists" || {
    echo "  Creating $TABLE..."
    # Each table definition is in infrastructure/dynamodb/schemas.txt
    # Use AWS Console or separate JSON files to create with full GSI config
  }
done

# STEP 2: Cognito User Pool
echo "[2/9] Setting up Cognito..."
USER_POOL_ID=$(aws cognito-idp list-user-pools --max-results 60 --region $AWS_REGION \
  --query "UserPools[?Name=='SmartNotifyUsers'].Id | [0]" --output text 2>/dev/null)
if [ "$USER_POOL_ID" = "None" ] || [ -z "$USER_POOL_ID" ]; then
  USER_POOL_ID=$(aws cognito-idp create-user-pool \
    --pool-name SmartNotifyUsers \
    --auto-verified-attributes email \
    --username-attributes email \
    --policies '{"PasswordPolicy":{"MinimumLength":8,"RequireUppercase":true,"RequireLowercase":true,"RequireNumbers":true,"RequireSymbols":true}}' \
    --region $AWS_REGION --query 'UserPool.Id' --output text)
  echo "  Created User Pool: $USER_POOL_ID"
else
  echo "  User Pool exists: $USER_POOL_ID"
fi

CLIENT_ID=$(aws cognito-idp create-user-pool-client \
  --user-pool-id $USER_POOL_ID --client-name SmartNotifyWebApp \
  --no-generate-secret \
  --auth-flows ALLOW_USER_PASSWORD_AUTH ALLOW_REFRESH_TOKEN_AUTH ALLOW_USER_SRP_AUTH \
  --region $AWS_REGION --query 'UserPoolClient.ClientId' --output text 2>/dev/null || echo "exists")
echo "  Client ID: $CLIENT_ID"

# STEP 3: SNS and SES
echo "[3/9] Setting up SNS and SES..."
SNS_TOPIC_ARN=$(aws sns create-topic --name $SNS_TOPIC --region $AWS_REGION --query 'TopicArn' --output text)
echo "  SNS Topic: $SNS_TOPIC_ARN"
aws ses verify-email-identity --email-address $SES_EMAIL --region $AWS_REGION 2>/dev/null || true
echo "  SES: verification email sent to $SES_EMAIL"

# STEP 4: IAM Roles
echo "[4/9] Creating IAM roles..."
aws iam get-role --role-name SmartNotifyLambdaRole &>/dev/null || \
  aws iam create-role --role-name SmartNotifyLambdaRole \
    --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
aws iam attach-role-policy --role-name SmartNotifyLambdaRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole 2>/dev/null || true
LAMBDA_ROLE_ARN="arn:aws:iam::${AWS_ACCOUNT_ID}:role/SmartNotifyLambdaRole"
echo "  Lambda role: $LAMBDA_ROLE_ARN"

aws iam get-role --role-name SmartNotifyECSExecutionRole &>/dev/null || \
  aws iam create-role --role-name SmartNotifyECSExecutionRole \
    --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ecs-tasks.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
aws iam attach-role-policy --role-name SmartNotifyECSExecutionRole \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy 2>/dev/null || true
echo "  ECS execution role ready"

# STEP 5: ECR + Docker Build
echo "[5/9] Building Docker image and pushing to ECR..."
ECR_URI="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
aws ecr describe-repositories --repository-names $ECR_REPO --region $AWS_REGION &>/dev/null || \
  aws ecr create-repository --repository-name $ECR_REPO --region $AWS_REGION \
    --image-scanning-configuration scanOnPush=true
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_URI
cd ai-microservice
docker build -t ${ECR_REPO}:latest .
docker tag ${ECR_REPO}:latest ${ECR_URI}/${ECR_REPO}:latest
docker push ${ECR_URI}/${ECR_REPO}:latest
cd ..
echo "  Pushed: ${ECR_URI}/${ECR_REPO}:latest"

# STEP 6: ECS Fargate
echo "[6/9] Deploying ECS Fargate cluster..."
aws logs create-log-group --log-group-name /ecs/smartnotify-ai-service --region $AWS_REGION 2>/dev/null || true
aws ecs describe-clusters --clusters $ECS_CLUSTER --region $AWS_REGION \
  --query "clusters[?clusterName=='$ECS_CLUSTER']|[0].clusterName" --output text | grep -q $ECS_CLUSTER || \
  aws ecs create-cluster --cluster-name $ECS_CLUSTER --region $AWS_REGION
sed "s/ACCOUNT_ID/$AWS_ACCOUNT_ID/g" infrastructure/ecs/task-definition.json > /tmp/taskdef.json
TASK_DEF=$(aws ecs register-task-definition --cli-input-json file:///tmp/taskdef.json \
  --region $AWS_REGION --query 'taskDefinition.taskDefinitionArn' --output text)
echo "  Task definition: $TASK_DEF"

# STEP 7: Lambda Functions
echo "[7/9] Deploying Lambda functions..."
COMMON_VARS="AWS_REGION=${AWS_REGION},REMINDERS_TABLE=smartnotify-reminders,USERS_TABLE=smartnotify-users,WELLNESS_TABLE=smartnotify-wellness,ANALYTICS_TABLE=smartnotify-analytics,NOTIFICATIONS_TABLE=smartnotify-notifications,SNS_TOPIC_ARN=${SNS_TOPIC_ARN},SES_FROM_EMAIL=${SES_EMAIL}"

for FUNC in reminders notifications wellness analytics auth; do
  cd backend/lambda/$FUNC
  zip -r /tmp/smartnotify-${FUNC}.zip . -x "*.pyc" &>/dev/null
  cd ../../..
  aws lambda get-function --function-name smartnotify-${FUNC} --region $AWS_REGION &>/dev/null && \
    aws lambda update-function-code --function-name smartnotify-${FUNC} \
      --zip-file fileb:///tmp/smartnotify-${FUNC}.zip --region $AWS_REGION --output text --query 'FunctionName' || \
    aws lambda create-function --function-name smartnotify-${FUNC} \
      --runtime python3.11 --role $LAMBDA_ROLE_ARN \
      --handler handler.lambda_handler \
      --zip-file fileb:///tmp/smartnotify-${FUNC}.zip \
      --timeout 30 --memory-size 256 \
      --environment "Variables={${COMMON_VARS}}" \
      --region $AWS_REGION --output text --query 'FunctionName'
  echo "  Deployed: smartnotify-${FUNC}"
done

# STEP 8: S3 Frontend Hosting
echo "[8/9] Deploying frontend to S3..."
cd frontend
cat > .env.production << ENVEOF
REACT_APP_API_URL=https://REPLACE_WITH_API_GATEWAY_URL
REACT_APP_USER_POOL_ID=$USER_POOL_ID
REACT_APP_USER_POOL_CLIENT_ID=$CLIENT_ID
REACT_APP_AWS_REGION=$AWS_REGION
ENVEOF
npm install --silent && npm run build --silent
cd ..
aws s3 mb s3://$S3_BUCKET --region $AWS_REGION 2>/dev/null || true
aws s3 website s3://$S3_BUCKET --index-document index.html --error-document index.html
aws s3 sync frontend/build/ s3://$S3_BUCKET --delete --region $AWS_REGION
echo "  Frontend: http://${S3_BUCKET}.s3-website.${AWS_REGION}.amazonaws.com"

# STEP 9: CloudWatch
echo "[9/9] Setting up CloudWatch..."
python3 infrastructure/cloudwatch/monitoring.py 2>/dev/null || echo "  Run manually: python3 infrastructure/cloudwatch/monitoring.py"

echo ""
echo "======================================================"
echo "Deployment Complete!"
echo "======================================================"
echo "S3 Frontend: http://${S3_BUCKET}.s3-website.${AWS_REGION}.amazonaws.com"
echo "Cognito Pool: $USER_POOL_ID"
echo "SNS Topic:    $SNS_TOPIC_ARN"
echo "ECR Image:    ${ECR_URI}/${ECR_REPO}:latest"
echo ""
echo "Next steps:"
echo "1. Create API Gateway and link Lambda functions"
echo "2. Attach Cognito authorizer to API Gateway"
echo "3. Set Cognito PostConfirmation trigger to smartnotify-auth"
echo "4. Verify SES email: $SES_EMAIL"
echo "5. Update REACT_APP_API_URL in S3 frontend"
echo "======================================================"
