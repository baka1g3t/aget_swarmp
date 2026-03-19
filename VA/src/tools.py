import os
import docker
import subprocess
import tempfile
import shutil
from crewai.tools import BaseTool
from src.config import settings

class CodeScannerTool(BaseTool):
    name: str = "Code Scanner"
    description: str = "Scans python files for static vulnerabilities using bandit"

    def _run(self, code_path: str) -> str:
        try:
            result = subprocess.run(
                ["bandit", "-r", code_path, "-f", "json"],
                capture_output=True, text=True, timeout=10
            )
            return result.stdout if result.stdout else "No static issues found"
        except Exception as e:
            return f"Scan error: {str(e)}"

class DockerSandboxTool(BaseTool):
    name: str = "Docker Sandbox"
    description: str = "Runs python code in isolated docker container to observe behavior"

    def _run(self, code_content: str) -> str:
        client = docker.from_env()
        temp_dir = tempfile.mkdtemp()
        script_path = os.path.join(temp_dir, "target.py")
        dockerfile_path = os.path.join(temp_dir, "Dockerfile")
        
        try:
            # Write the target code
            with open(script_path, "w") as f:
                f.write(code_content)
            
            # Write inline Dockerfile (FIX: no need to copy from project root)
            dockerfile_content = """FROM python:3.11-slim
WORKDIR /sandbox
RUN pip install --no-cache-dir requests flask
COPY target.py /sandbox/target.py
RUN useradd -m sandboxuser
USER sandboxuser
CMD ["python", "target.py"]
"""
            with open(dockerfile_path, "w") as f:
                f.write(dockerfile_content)
            
            # Build image from temp directory (Dockerfile now exists here)
            client.images.build(
                path=temp_dir, 
                tag=settings.DOCKER_IMAGE, 
                quiet=True,
                rm=True
            )
            
            # Run container with security restrictions
            container = client.containers.run(
                settings.DOCKER_IMAGE,
                detach=True,
                network_disabled=True,
                mem_limit="128m",
                cpu_quota=50000,
                read_only=True,
                tmpfs={'/tmp': 'rw,noexec,nosuid,size=50m'}
            )
            
            try:
                container.wait(timeout=settings.SANDBOX_TIMEOUT)
                logs = container.logs().decode('utf-8', errors='ignore')
                return f"Execution Output:\n{logs}" if logs else "Code executed successfully with no output"
            except Exception as e:
                return f"Execution Timeout or Error: {str(e)}"
            finally:
                container.remove(force=True)
                
        except docker.errors.DockerException as e:
            return f"Docker Error: {str(e)}"
        except Exception as e:
            return f"Sandbox Error: {str(e)}"
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)