# Alternative Installation Guide (Without Conda)

## ✅ Installing SESA Without Conda

Since conda is not available, here are alternative methods to get the GLPK solver working.

---

## Method 1: Use Pre-built GLPK for Windows (Recommended)

### Step 1: Install Python Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Download GLPK for Windows
1. Download GLPK from: https://sourceforge.net/projects/winglpk/files/winglpk/GLPK-4.65/
2. Extract the ZIP file (e.g., to `C:\glpk`)
3. Add GLPK to your PATH:
   - Right-click "This PC" → Properties → Advanced System Settings
   - Click "Environment Variables"
   - Under "System Variables", find "Path" and click "Edit"
   - Click "New" and add: `C:\glpk\w64` (or wherever you extracted it)
   - Click OK on all dialogs

### Step 3: Test Installation
```powershell
python test_installation.py
```

---

## Method 2: Use CBC Solver Instead (Easier!)

CBC solver is often easier to install on Windows.

### Step 1: Install Python Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Download CBC Solver
1. Download from: https://github.com/coin-or/Cbc/releases
2. Look for `Cbc-releases.X.X.X-w64-msvc16-md.zip`
3. Extract and add to PATH (similar to GLPK above)

### Step 3: Use CBC in the App
When you run the Streamlit app, select **"cbc"** from the Solver dropdown in the sidebar.

---

## Method 3: Install Conda First (If You Want)

If you'd like to use conda in the future:

### Download Miniconda
1. Go to: https://docs.conda.io/en/latest/miniconda.html
2. Download "Miniconda3 Windows 64-bit"
3. Install (check "Add to PATH" during installation)
4. Restart PowerShell
5. Then run: `conda install -c conda-forge glpk`

---

## Method 4: Quick Test Without Solver (Just to See the App)

You can actually run the Streamlit app and see the interface without a solver installed!

```powershell
streamlit run app.py
```

The app will load, you can adjust all parameters, but when you click "Run Optimization" it will show an error about the solver. This is still useful to see the interface and understand the project.

---

## ⚡ Recommended Quick Start (No Solver Needed for Demo)

### Option A: Just See the Interface
```powershell
# Install Python packages only
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

You'll see the full interface, all controls, and the "About" tab with project information. The optimization won't run, but you can still demonstrate the UI!

### Option B: Use Online GLPK (Advanced)
Some Python packages provide GLPK bindings:
```powershell
pip install swiglpk
```

Then modify the solver call in the code to use the Python-bundled version.

---

## 🎯 What I Recommend Right Now

**For immediate demo purposes:**

1. **Install Python packages:**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Run the app:**
   ```powershell
   streamlit run app.py
   ```

3. **Explore the interface:**
   - See all 5 tabs
   - Read the "About" section
   - Understand the project structure
   - View the mathematical formulation

4. **For actual optimization:**
   - Download GLPK from the link above (Method 1)
   - OR install Miniconda (Method 3)
   - OR use CBC solver (Method 2)

---

## 🆘 Still Having Issues?

### Check Python Installation
```powershell
python --version
pip --version
```

Should show Python 3.8 or higher.

### Reinstall Dependencies
```powershell
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Test Without Solver
The app will still work partially - you can see all the UI, documentation, and understand the project even without running the actual optimization.

---

## 📞 Next Steps

**Immediate (No Solver Required):**
```powershell
pip install -r requirements.txt
streamlit run app.py
```

**For Full Functionality:**
- Choose Method 1, 2, or 3 above to install a solver
- Then re-run the app

---

## 💡 Pro Tip

For PhD application demonstrations, you can:
1. Run the app without a solver to show the interface
2. Use pre-computed results (run optimization on another machine)
3. Show the code and mathematical formulation instead
4. Deploy to Streamlit Cloud (which can have GLPK pre-installed via packages.txt)

The project is still impressive even without live optimization!

---

**Let's get you started! Run this now:**
```powershell
pip install -r requirements.txt
streamlit run app.py
```
