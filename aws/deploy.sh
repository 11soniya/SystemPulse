#!/bin/bash

# AWS Deployment Script for System Monitoring Tool
set -e

# Configuration
STACK_NAME="${ENVIRONMENT_NAME:-prod}-monitoring-stack"
REGION="${AWS_REGION:-us-east-1}"
KEY_PAIR="${KEY_PAIR_NAME}"
ALERT_EMAIL="${ALERT_EMAIL}"
INSTANCE_TYPE="${INSTANCE_TYPE:-t3.medium}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting deployment of System Monitoring Tool${NC}"
echo "================================================"

# Check AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}AWS CLI not found. Please install it first.${NC}"
    exit 1
fi

# Check required environment variables
if [ -z "$KEY_PAIR" ]; then
    echo -e "${RED}KEY_PAIR_NAME environment variable is required${NC}"
    exit 1
fi

if [ -z "$ALERT_EMAIL" ]; then
    echo -e "${RED}ALERT_EMAIL environment variable is required${NC}"
    exit 1
fi

echo -e "${YELLOW}Configuration:${NC}"
echo "  Stack Name: $STACK_NAME"
echo "  Region: $REGION"
echo "  Instance Type: $INSTANCE_TYPE"
echo "  Alert Email: $ALERT_EMAIL"
echo ""

# Validate CloudFormation template
echo -e "${YELLOW}Validating CloudFormation template...${NC}"
aws cloudformation validate-template \
    --template-body file://cloudformation.yml \
    --region $REGION

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Template is valid${NC}"
else
    echo -e "${RED}✗ Template validation failed${NC}"
    exit 1
fi

# Check if stack exists
STACK_EXISTS=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION 2>&1 || true)

if echo "$STACK_EXISTS" | grep -q "does not exist"; then
    echo -e "${YELLOW}Creating new stack...${NC}"
    OPERATION="create-stack"
else
    echo -e "${YELLOW}Updating existing stack...${NC}"
    OPERATION="update-stack"
fi

# Deploy stack
echo -e "${YELLOW}Deploying CloudFormation stack...${NC}"
aws cloudformation $OPERATION \
    --stack-name $STACK_NAME \
    --template-body file://cloudformation.yml \
    --parameters \
        ParameterKey=EnvironmentName,ParameterValue=${ENVIRONMENT_NAME:-prod} \
        ParameterKey=InstanceType,ParameterValue=$INSTANCE_TYPE \
        ParameterKey=KeyPairName,ParameterValue=$KEY_PAIR \
        ParameterKey=AlertEmail,ParameterValue=$ALERT_EMAIL \
    --capabilities CAPABILITY_IAM \
    --region $REGION

# Wait for stack completion
echo -e "${YELLOW}Waiting for stack to complete...${NC}"
if [ "$OPERATION" = "create-stack" ]; then
    aws cloudformation wait stack-create-complete \
        --stack-name $STACK_NAME \
        --region $REGION
else
    aws cloudformation wait stack-update-complete \
        --stack-name $STACK_NAME \
        --region $REGION 2>&1 || true
fi

# Get stack outputs
echo -e "${GREEN}Stack deployment complete!${NC}"
echo ""
echo -e "${YELLOW}Stack Outputs:${NC}"
aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs' \
    --output table

# Get ALB DNS name
ALB_DNS=$(aws cloudformation describe-stacks \
    --stack-name $STACK_NAME \
    --region $REGION \
    --query 'Stacks[0].Outputs[?OutputKey==`ALBEndpoint`].OutputValue' \
    --output text)

echo ""
echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}Deployment Successful!${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo -e "${YELLOW}Access URLs:${NC}"
echo "  Application: http://$ALB_DNS:5000"
echo "  Prometheus: http://$ALB_DNS:9090"
echo "  Grafana: http://$ALB_DNS:3000 (admin/admin)"
echo "  Alertmanager: http://$ALB_DNS:9093"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "  1. Check your email to confirm SNS subscription"
echo "  2. Access Grafana and change default password"
echo "  3. Import custom dashboards from grafana/dashboards/"
echo "  4. Configure Slack/PagerDuty webhooks in Alertmanager"
echo ""
echo -e "${GREEN}To delete the stack:${NC}"
echo "  aws cloudformation delete-stack --stack-name $STACK_NAME --region $REGION"
