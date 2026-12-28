@echo off
setlocal
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js 24.19.0 or newer is required for the optional CAD workbench.
  exit /b 1
)
for /f "tokens=1" %%v in ('node -p "process.versions.node"') do set NODE_VERSION=%%v
echo Detected Node.js %NODE_VERSION%
npm install --prefix tools/replicad/packages/replicad --workspaces=false
if errorlevel 1 exit /b 1
npm run build --prefix tools/replicad/packages/replicad --workspaces=false
if errorlevel 1 exit /b 1
npm install --prefix frontend/cad
if errorlevel 1 exit /b 1
npm test --prefix frontend/cad
if errorlevel 1 exit /b 1
npm run build --prefix frontend/cad
if errorlevel 1 exit /b 1
echo CAD workbench built. Start GAIAGENESIS and open http://127.0.0.1:8765/cad/
