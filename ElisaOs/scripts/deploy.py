#!/usr/bin/env python3
"""
Deployment script for Sports Betting AI Agent
"""

import asyncio
import logging
import subprocess
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

async def deploy():
    """Deploy the sports betting agent"""
    logger.info("Starting deployment...")
    
    try:
        # Check prerequisites
        await check_prerequisites()
        
        # Build Docker image
        await build_docker_image()
        
        # Deploy with Docker Compose
        await deploy_with_docker_compose()
        
        # Run health checks
        await run_health_checks()
        
        logger.info("Deployment completed successfully")
        
    except Exception as e:
        logger.error(f"Deployment failed: {e}")
        raise

async def check_prerequisites():
    """Check deployment prerequisites"""
    logger.info("Checking prerequisites...")
    
    # Check if Docker is installed
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception("Docker is not installed or not running")
        logger.info(f"Docker version: {result.stdout.strip()}")
    except FileNotFoundError:
        raise Exception("Docker is not installed")
    
    # Check if Docker Compose is installed
    try:
        result = subprocess.run(['docker-compose', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception("Docker Compose is not installed")
        logger.info(f"Docker Compose version: {result.stdout.strip()}")
    except FileNotFoundError:
        raise Exception("Docker Compose is not installed")
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        logger.warning(".env file not found. Please create one from env.example")
    
    logger.info("Prerequisites check completed")

async def build_docker_image():
    """Build Docker image"""
    logger.info("Building Docker image...")
    
    try:
        result = subprocess.run([
            'docker', 'build', '-t', 'sports-betting-agent', '.'
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"Docker build failed: {result.stderr}")
            
        logger.info("Docker image built successfully")
        
    except Exception as e:
        logger.error(f"Failed to build Docker image: {e}")
        raise

async def deploy_with_docker_compose():
    """Deploy with Docker Compose"""
    logger.info("Deploying with Docker Compose...")
    
    try:
        # Stop existing containers
        subprocess.run(['docker-compose', 'down'], capture_output=True)
        
        # Start services
        result = subprocess.run([
            'docker-compose', 'up', '-d'
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(f"Docker Compose deployment failed: {result.stderr}")
            
        logger.info("Docker Compose deployment completed")
        
    except Exception as e:
        logger.error(f"Failed to deploy with Docker Compose: {e}")
        raise

async def run_health_checks():
    """Run health checks"""
    logger.info("Running health checks...")
    
    # Wait for services to start
    await asyncio.sleep(30)
    
    # Check if containers are running
    try:
        result = subprocess.run([
            'docker-compose', 'ps'
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception("Failed to check container status")
            
        logger.info("Container status:")
        logger.info(result.stdout)
        
        # Check if main service is healthy
        result = subprocess.run([
            'docker-compose', 'exec', '-T', 'sports-betting-agent', 'python', '-c', 'print("Health check passed")'
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception("Health check failed")
            
        logger.info("Health checks passed")
        
    except Exception as e:
        logger.error(f"Health checks failed: {e}")
        raise

async def rollback():
    """Rollback deployment"""
    logger.info("Rolling back deployment...")
    
    try:
        # Stop all services
        subprocess.run(['docker-compose', 'down'], capture_output=True)
        
        # Remove images
        subprocess.run(['docker', 'rmi', 'sports-betting-agent'], capture_output=True)
        
        logger.info("Rollback completed")
        
    except Exception as e:
        logger.error(f"Rollback failed: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) > 1 and sys.argv[1] == "rollback":
        asyncio.run(rollback())
    else:
        asyncio.run(deploy())
