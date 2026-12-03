\# Day 18 Helpdesk Bot – Operations Runbook



\## 1. Service Overview



The AI Helpdesk Bot is a FastAPI application that answers HR and IT policy questions using Retrieval-Augmented Generation (RAG), ChromaDB and Gemini.



\- API: FastAPI

\- Container: Docker

\- Health endpoint: `/health`

\- Question endpoint: `/ask`

\- API documentation: `/docs`



\## 2. Health Monitoring



Check service health:



```powershell

Invoke-RestMethod http://localhost:8000/health

```



Expected response:



```json

{"status":"healthy"}

```



Check container status:



```powershell

docker ps

```



Inspect application logs:



```powershell

docker logs --tail 100 day18-helpdesk-bot

```



\## 3. Alerts and Failure Conditions



Investigate the service when:



\- Docker reports the container as unhealthy or stopped.

\- API requests repeatedly return HTTP 500 or 503.

\- API requests return HTTP 429 due to rate limiting.

\- Gemini reports quota errors, timeouts or service failures.

\- The circuit breaker opens after repeated provider failures.

\- Request processing latency increases significantly.



\## 4. Troubleshooting



\### Service unavailable



1\. Check container status.

2\. Inspect Docker logs.

3\. Check the `/health` endpoint.

4\. Verify required environment variables are configured.



\### Authentication failure



1\. Verify that `API\_AUTH\_TOKEN` is configured.

2\. Send the token using the Bearer authentication scheme.

3\. Never expose tokens in logs or source control.



\### AI provider failure



1\. Inspect provider error logs.

2\. Check API quota and connectivity.

3\. Verify the configured Gemini model.

4\. Configure `GEMINI\_FALLBACK\_MODEL` if a backup model is available.



\### Rate limiting



The API allows 10 requests per client IP per 60 seconds. Wait for the limit window to reset before retrying.



\## 5. Reliability Controls



\- Provider timeout: 15 seconds.

\- Retry policy: Up to 4 attempts.

\- Circuit breaker: Opens after 3 failures.

\- Circuit recovery period: 30 seconds.

\- API rate limit: 10 requests per 60 seconds.

\- Authentication: Bearer token required for `/ask`.



The rate limiter uses in-memory storage and is intended for this lab deployment. A shared store such as Redis is recommended for multi-worker production deployments.



\## 6. Rollback Procedure



\### Application rollback



1\. Stop the current container:



```powershell

docker stop day18-helpdesk-bot

```



2\. Start the previously validated image, if available:



```powershell

docker run -d --name day18-helpdesk-bot -p 8000:8000 --env-file .env day18-helpdesk-bot:local

```



Use the previous known-good image tag when rolling back a changed release.



\### Code rollback



Use Git to inspect previous commits:



```powershell

git log --oneline

```



Revert an unwanted commit:



```powershell

git revert COMMIT\_ID

```



Rebuild and test the image before redeployment.



\## 7. Model and Prompt Rollback



\- Keep the previous working model name documented.

\- Change `GEMINI\_MODEL` to the previous validated model when necessary.

\- Configure `GEMINI\_FALLBACK\_MODEL` with a supported backup model.

\- Maintain prompt versions in Git.

\- Revert prompt changes using Git when evaluation results deteriorate.

\- Restart the application after changing environment configuration.



\## 8. Security Practices



\- Store API credentials in `.env`.

\- Never commit `.env` or expose API tokens.

\- Use separate API and MCP authentication tokens.

\- Keep `/ask` protected by authentication.

\- Avoid logging request bodies, questions and credentials.

\- Keep dependencies and container images updated.



\## 9. Recovery Verification



After recovery:



1\. Confirm the container is running.

2\. Verify `/health`.

3\. Test `/ask` with valid authentication.

4\. Confirm expected policy retrieval and response.

5\. Inspect logs for errors.

6\. Run automated tests.



\## 10. Deployment Evidence



Record the following for evaluation:



\- Successful Docker image build.

\- Healthy running container.

\- Successful authenticated API request.

\- Automated test results.

\- Successful GitHub Actions workflow.

\- This runbook.



\*\*End of Runbook\*\*

