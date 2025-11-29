# Running the SESA Streamlit App

## Quick Start

### 1. Install Streamlit
```bash
pip install streamlit
```

### 2. Launch the App
```bash
streamlit run app.py
```

The app will automatically open in your browser at `http://localhost:8501`

## What You'll See

### 🎛️ Interactive Sidebar
Adjust system parameters in real-time:
- **Battery**: Capacity, power, efficiency, initial charge
- **Solar PV**: Installed capacity
- **Electric Vehicle**: Energy demand, charge rate, deadline
- **Grid**: Import/export limits, feed-in tariff
- **Solver**: Choose GLPK or CBC

### 📊 Five Interactive Tabs

#### 1. Dashboard
- **Key Metrics**: Expected cost, best/worst case, EV charging status
- **Input Data Visualization**: Price profile, load profile, PV scenarios
- **Real-time Updates**: All charts update when you change parameters

#### 2. Results & Analysis
- **Battery Schedule**: Charge/discharge patterns across scenarios
- **Battery SOC**: State of charge evolution
- **Grid Exchange**: Import/export patterns
- **EV Charging**: Optimal charging schedule
- **Cost Analysis**: Scenario costs and hourly contributions

#### 3. Scenario Comparison
- **Energy Flow Charts**: Stacked area charts showing PV, battery, and grid contributions
- **Comparison Table**: Detailed metrics for each scenario
- **Visual Insights**: See how strategies differ between sunny, average, and cloudy days

#### 4. About the Project
- **Project Overview**: What SESA does and why
- **Mathematical Formulation**: Decision variables, objective, constraints
- **PhD Relevance**: How this demonstrates research competencies
- **Technology Stack**: Tools and frameworks used
- **Research Extensions**: Future work possibilities

#### 5. Export Data
- **JSON Export**: Complete results with all decision variables
- **CSV Export**: Tabular data for spreadsheet analysis
- **Summary Report**: Markdown report with key findings
- **Timestamp**: All exports include generation timestamp

## Features

### ⚡ Real-Time Optimization
- Click "Run Optimization" to solve the stochastic programming problem
- Results appear in seconds (typically 2-5 seconds)
- All visualizations update automatically

### 🎨 Interactive Visualizations
- High-quality matplotlib charts
- Color-coded scenarios (Sunny=Orange, Average=Blue, Cloudy=Teal)
- Hover tooltips and legends
- Professional academic styling

### 💾 Data Export
- Download results in multiple formats
- Share findings with advisors or collaborators
- Import into other analysis tools

### 📱 Responsive Design
- Works on desktop, tablet, and mobile
- Sidebar collapses on small screens
- Charts adapt to screen size

## Tips for Best Experience

### Experiment with Parameters
Try these scenarios to see how the optimization adapts:

1. **Large Battery**: Set capacity to 20 kWh → See increased arbitrage
2. **High PV**: Set capacity to 10 kW → More self-consumption
3. **Tight EV Deadline**: Set deadline to 6 AM → More concentrated charging
4. **No Grid Export**: Set max export to 0 kW → Different battery strategy

### Compare Scenarios
1. Run optimization with default settings
2. Note the expected cost
3. Change one parameter (e.g., battery capacity)
4. Run again and compare costs
5. See how the optimal strategy changes!

### Educational Use
Perfect for:
- PhD application demonstrations
- Teaching energy systems optimization
- Explaining stochastic programming
- Showcasing Python/Streamlit skills

## Troubleshooting

### "Solver not available"
- Install GLPK: `conda install -c conda-forge glpk`
- Or try CBC solver from the sidebar

### App won't start
- Check Python version (3.8+): `python --version`
- Reinstall dependencies: `pip install -r requirements.txt`
- Check for port conflicts: Try `streamlit run app.py --server.port=8502`

### Slow performance
- Reduce battery capacity range
- Close other browser tabs
- Use a faster solver (CBC is often quicker than GLPK)

### Charts not displaying
- Update matplotlib: `pip install --upgrade matplotlib`
- Clear Streamlit cache: Click "Clear cache" in hamburger menu
- Refresh browser (Ctrl+R or Cmd+R)

## Keyboard Shortcuts

- `R`: Rerun the app
- `C`: Clear cache
- `S`: Open settings
- `/`: Focus search (in sidebar)

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for instructions on:
- Deploying to Streamlit Cloud (free!)
- Heroku deployment
- Docker containerization
- Custom domain setup

## Next Steps

1. ✅ Run the app locally
2. ✅ Experiment with different parameters
3. ✅ Export results for your PhD application
4. ✅ Deploy to Streamlit Cloud to share with others
5. ✅ Customize the app for your specific use case

## Support

- **Documentation**: See README.md for project details
- **Deployment**: See DEPLOYMENT.md for hosting options
- **Code**: Check walkthrough.md for implementation details

---

**Enjoy optimizing! ⚡**
