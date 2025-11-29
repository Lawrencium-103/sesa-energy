# Streamlit Deployment Guide

## Running Locally

### 1. Install Dependencies
```bash
pip install -r requirements.txt
conda install -c conda-forge glpk
```

### 2. Run the App
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Deploying to Streamlit Cloud

### 1. Prepare Repository
Ensure your repository has:
- `app.py` (main Streamlit application)
- `requirements.txt` (Python dependencies)
- `sesa/` directory (all modules)
- `.streamlit/config.toml` (optional configuration)

### 2. Create Streamlit Cloud Account
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"

### 3. Deploy
1. Select your repository
2. Branch: `main`
3. Main file path: `app.py`
4. Click "Deploy"

### 4. Configure Solver
Since Streamlit Cloud doesn't have GLPK by default, you need to add it via `packages.txt`:

Create `packages.txt` in your repository root:
```
glpk-utils
libglpk-dev
```

Or use the CBC solver which is more commonly available.

## Alternative: Deploy to Heroku

### 1. Create Procfile
```
web: sh setup.sh && streamlit run app.py
```

### 2. Create setup.sh
```bash
mkdir -p ~/.streamlit/

echo "\
[general]\n\
email = \"your.email@example.com\"\n\
" > ~/.streamlit/credentials.toml

echo "\
[server]\n\
headless = true\n\
enableCORS=false\n\
port = $PORT\n\
" > ~/.streamlit/config.toml
```

### 3. Create runtime.txt
```
python-3.10.12
```

### 4. Deploy
```bash
heroku create your-app-name
git push heroku main
```

## Docker Deployment

### 1. Create Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    glpk-utils \
    libglpk-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 2. Build and Run
```bash
docker build -t sesa-app .
docker run -p 8501:8501 sesa-app
```

## Configuration Options

Create `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = true

[browser]
gatherUsageStats = false
```

## Troubleshooting

### Solver Not Found
If you get "Solver not available" error:
1. Check that GLPK is installed: `glpsol --version`
2. Try using CBC instead: Change solver in sidebar to "cbc"
3. For Streamlit Cloud, ensure `packages.txt` is configured

### Memory Issues
If optimization fails due to memory:
1. Reduce battery capacity slider range
2. Use fewer scenarios (modify data generator)
3. Increase Streamlit Cloud resources (paid tier)

### Slow Performance
1. Cache expensive operations with `@st.cache_data`
2. Reduce plot resolution
3. Use session state to avoid re-running optimization

## Performance Optimization

Add caching to app.py:

```python
@st.cache_data
def run_optimization(battery_capacity, battery_power, ...):
    # Your optimization code
    return results
```

## Security Considerations

For production deployment:
1. Add authentication (Streamlit Cloud supports this)
2. Rate limit optimization runs
3. Validate all user inputs
4. Set resource limits (max battery capacity, etc.)

## Monitoring

Track app usage with Streamlit Cloud analytics:
- Number of visitors
- Session duration
- Error rates
- Resource usage

## Support

For deployment issues:
- Streamlit Docs: https://docs.streamlit.io
- Community Forum: https://discuss.streamlit.io
- GitHub Issues: Your repository issues page
