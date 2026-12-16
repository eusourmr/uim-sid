@echo off
setlocal
cd /d "%~dp0.."
if not exist "rust\target\release\uim-native.exe" (
  echo Build first / Compile primeiro:
  echo cargo build --release --locked --offline --manifest-path rust/Cargo.toml
  pause
  exit /b 2
)
"rust\target\release\uim-native.exe"
set "rc=%errorlevel%"
if not "%rc%"=="0" pause
exit /b %rc%
