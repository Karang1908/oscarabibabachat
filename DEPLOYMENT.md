# Deploying Financial Advisor on Alibaba Cloud

This guide provides multiple options for deploying your AI Financial Advisor application on Alibaba Cloud.

## Prerequisites

- Alibaba Cloud account with billing enabled
- Your application already configured with Alibaba Cloud Model Studio credentials
- Domain name (optional, for custom domains)

## Option 1: Elastic Compute Service (ECS) - Recommended

### Step 1: Create an ECS Instance

1. **Login to Alibaba Cloud Console**
   - Go to [Alibaba Cloud Console](https://ecs.console.aliyun.com)
   - Navigate to Elastic Compute Service

2. **Create Instance**
   - Click "Create Instance"
   - Choose region (same as your Model Studio region for better performance)
   - Instance Type: `ecs.t6-c1m2.large` or higher
   - Image: Ubuntu 20.04 LTS or CentOS 8
   - Storage: 40GB SSD minimum
   - Network: VPC (create new if needed)
   - Security Group: Allow HTTP (80), HTTPS (443), SSH (22), and custom port (8501)

3. **Configure Security Group**
   ```bash
   # Allow inbound rules:
   - Port 22 (SSH)
   - Port 80 (HTTP)
   - Port 443 (HTTPS)
   - Port 8501 (Streamlit)
   ```

### Step 2: Setup the Server

1. **Connect to your ECS instance**
   ```bash
   ssh root@your-ecs-ip
   ```

2. **Install dependencies**
   ```bash
   # Update system
   apt update && apt upgrade -y
   
   # Install Python 3.9+
   apt install python3 python3-pip python3-venv git nginx -y
   
   # Install Node.js (for potential frontend builds)
   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
   apt install nodejs -y
   ```

3. **Clone and setup your application**
   ```bash
   # Clone your repository
   git clone <your-repo-url> /opt/financial-advisor
   cd /opt/financial-advisor
   
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate
   
   # Install requirements
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy and edit environment file
   cp .env.example .env
   nano .env
   
   # Set your production values:
   DASHSCOPE_API_KEY=your_api_key
   ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
   FINNHUB_API_KEY=your_finnhub_key
   APP_PORT=8501
   ```

### Step 3: Setup Process Management

1. **Create systemd service**
   ```bash
   nano /etc/systemd/system/financial-advisor.service
   ```

   ```ini
   [Unit]
   Description=Financial Advisor Streamlit App
   After=network.target
   
   [Service]
   Type=simple
   User=root
   WorkingDirectory=/opt/financial-advisor
   Environment=PATH=/opt/financial-advisor/venv/bin
   ExecStart=/opt/financial-advisor/venv/bin/streamlit run app.py --server.port=8501 --server.address=0.0.0.0
   Restart=always
   RestartSec=3
   
   [Install]
   WantedBy=multi-user.target
   ```

2. **Start the service**
   ```bash
   systemctl daemon-reload
   systemctl enable financial-advisor
   systemctl start financial-advisor
   systemctl status financial-advisor
   ```

### Step 4: Setup Nginx Reverse Proxy

1. **Configure Nginx**
   ```bash
   nano /etc/nginx/sites-available/financial-advisor
   ```

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;  # Replace with your domain or IP
   
       location / {
           proxy_pass http://127.0.0.1:8501;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

2. **Enable the site**
   ```bash
   ln -s /etc/nginx/sites-available/financial-advisor /etc/nginx/sites-enabled/
   nginx -t
   systemctl restart nginx
   ```

### Step 5: Setup SSL (Optional but Recommended)

```bash
# Install Certbot
apt install certbot python3-certbot-nginx -y

# Get SSL certificate
certbot --nginx -d your-domain.com

# Auto-renewal
crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## Option 2: Function Compute (Serverless)

### Step 1: Prepare Application for Serverless

1. **Create serverless entry point**
   ```python
   # serverless_app.py
   import streamlit as st
   from app import main
   
   if __name__ == "__main__":
       main()
   ```

2. **Create requirements for Function Compute**
   ```bash
   # Create a lightweight requirements.txt
   echo "streamlit==1.28.0" > requirements_fc.txt
   echo "your-other-dependencies" >> requirements_fc.txt
   ```

### Step 2: Deploy to Function Compute

1. **Install Funcraft CLI**
   ```bash
   npm install @alicloud/fun -g
   ```

2. **Create template.yml**
   ```yaml
   ROSTemplateFormatVersion: '2015-09-01'
   Transform: 'Aliyun::Serverless-2018-04-03'
   Resources:
     financial-advisor:
       Type: 'Aliyun::Serverless::Service'
       Properties:
         Description: 'Financial Advisor Service'
       financial-advisor-app:
         Type: 'Aliyun::Serverless::Function'
         Properties:
           Description: 'Financial Advisor Streamlit App'
           CodeUri: './'
           Handler: 'serverless_app.handler'
           Runtime: python3.9
           Timeout: 300
           MemorySize: 1024
           EnvironmentVariables:
             DASHSCOPE_API_KEY: 'your-api-key'
   ```

3. **Deploy**
   ```bash
   fun deploy
   ```

## Option 3: Container Service for Kubernetes (ACK)

### Step 1: Create Dockerfile

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Step 2: Build and Push to Container Registry

```bash
# Build image
docker build -t financial-advisor .

# Tag for Alibaba Cloud Container Registry
docker tag financial-advisor:latest registry.cn-hangzhou.aliyuncs.com/your-namespace/financial-advisor:latest

# Push to registry
docker push registry.cn-hangzhou.aliyuncs.com/your-namespace/financial-advisor:latest
```

### Step 3: Deploy to ACK

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: financial-advisor
spec:
  replicas: 2
  selector:
    matchLabels:
      app: financial-advisor
  template:
    metadata:
      labels:
        app: financial-advisor
    spec:
      containers:
      - name: financial-advisor
        image: registry.cn-hangzhou.aliyuncs.com/your-namespace/financial-advisor:latest
        ports:
        - containerPort: 8501
        env:
        - name: DASHSCOPE_API_KEY
          value: "your-api-key"
---
apiVersion: v1
kind: Service
metadata:
  name: financial-advisor-service
spec:
  selector:
    app: financial-advisor
  ports:
  - port: 80
    targetPort: 8501
  type: LoadBalancer
```

```bash
kubectl apply -f deployment.yaml
```

## Option 4: Simple Application Server (SAS)

1. **Create SAS application**
   - Go to Simple Application Server console
   - Choose "Application" template
   - Select "Node.js" or "Python" template
   - Upload your application code

2. **Configure application**
   ```bash
   # In SAS terminal
   cd /data/wwwroot
   git clone your-repo
   cd your-app
   pip3 install -r requirements.txt
   ```

3. **Setup startup script**
   ```bash
   # Create startup.sh
   #!/bin/bash
   cd /data/wwwroot/your-app
   source venv/bin/activate
   streamlit run app.py --server.port=8501 --server.address=0.0.0.0
   ```

## Post-Deployment Steps

### 1. Configure Domain (Optional)

1. **Purchase domain from Alibaba Cloud**
2. **Configure DNS**
   - Add A record pointing to your ECS IP
   - Add CNAME for www subdomain

### 2. Setup Monitoring

```bash
# Install monitoring agent
wget http://cms-agent-cn-hangzhou.oss-cn-hangzhou.aliyuncs.com/cms-go-agent/2.1.55/cms-go-agent.linux-amd64.tar.gz
tar -xzf cms-go-agent.linux-amd64.tar.gz
./cms-go-agent/wrapper/wrapper.sh install
```

### 3. Setup Backup

```bash
# Create backup script
cat > /opt/backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
tar -czf /opt/backups/financial-advisor_$DATE.tar.gz /opt/financial-advisor
# Keep only last 7 backups
find /opt/backups -name "financial-advisor_*.tar.gz" -mtime +7 -delete
EOF

chmod +x /opt/backup.sh

# Add to crontab
echo "0 2 * * * /opt/backup.sh" | crontab -
```

## Troubleshooting

### Common Issues

1. **Port not accessible**
   ```bash
   # Check if service is running
   systemctl status financial-advisor
   
   # Check if port is open
   netstat -tlnp | grep 8501
   
   # Check security group settings in Alibaba Cloud console
   ```

2. **Memory issues**
   ```bash
   # Monitor memory usage
   htop
   
   # Increase swap if needed
   fallocate -l 2G /swapfile
   chmod 600 /swapfile
   mkswap /swapfile
   swapon /swapfile
   ```

3. **SSL certificate issues**
   ```bash
   # Check certificate status
   certbot certificates
   
   # Renew manually
   certbot renew
   ```

### Performance Optimization

1. **Enable caching**
   ```python
   # Add to your Streamlit app
   @st.cache_data
   def expensive_function():
       # Your expensive computation
       pass
   ```

2. **Use CDN**
   - Configure Alibaba Cloud CDN for static assets
   - Point CDN to your ECS instance

3. **Database optimization**
   - Consider using ApsaraDB for persistent data
   - Implement connection pooling

## Cost Optimization

1. **Use Spot Instances** for development
2. **Auto Scaling** for production workloads
3. **Reserved Instances** for predictable workloads
4. **Monitor usage** with Cost Management tools

## Security Best Practices

1. **Regular updates**
   ```bash
   apt update && apt upgrade -y
   ```

2. **Firewall configuration**
   ```bash
   ufw enable
   ufw allow ssh
   ufw allow 'Nginx Full'
   ```

3. **API key security**
   - Use environment variables
   - Rotate keys regularly
   - Monitor API usage

4. **Access control**
   - Use IAM roles
   - Implement authentication if needed
   - Regular security audits

Your Financial Advisor application is now ready for production deployment on Alibaba Cloud!