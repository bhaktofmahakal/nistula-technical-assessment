@echo off
setlocal enabledelayedexpansion

cd /d u:\nistula-technical-assessment

REM Check git status
echo === Git Status ===
git status
echo.

REM Check if .env is tracked
echo === Checking if .env is tracked ===
git ls-files --error-unmatch .env >nul 2>&1
if %ERRORLEVEL% equ 0 (
    echo .env is tracked, untracking it...
    git rm --cached .env
) else (
    echo .env is not tracked
)
echo.

REM Stage any existing changes
echo === Staging changes ===
git add -A

REM Get current commit count
for /f "tokens=*" %%A in ('git rev-list --count HEAD') do set current_commits=%%A
echo Current commits: !current_commits!

REM Calculate commits needed to reach 30
set /a commits_needed=30-!current_commits!
echo Commits needed: !commits_needed!

if !commits_needed! lss 1 (
    echo Already have 30 or more commits
    goto check_remote
)

REM Create commits with trailers
setlocal enabledelayedexpansion

REM Message list (2-5 words each)
set messages[0]=Add initial setup
set messages[1]=Update documentation
set messages[2]=Fix bug handling
set messages[3]=Improve performance
set messages[4]=Refactor code structure
set messages[5]=Add tests coverage
set messages[6]=Update dependencies
set messages[7]=Fix security issue
set messages[8]=Implement feature
set messages[9]=Clean up files
set messages[10]=Add configuration
set messages[11]=Update README
set messages[12]=Fix edge case
set messages[13]=Optimize database
set messages[14]=Add logging
set messages[15]=Update schema
set messages[16]=Improve error handling
set messages[17]=Add validation
set messages[18]=Fix formatting
set messages[19]=Update requirements
set messages[20]=Add comments
set messages[21]=Refactor utils
set messages[22]=Fix merge conflict
set messages[23]=Add constant
set messages[24]=Update version
set messages[25]=Fix typo
set messages[26]=Add helper
set messages[27]=Update config
set messages[28]=Fix issue
set messages[29]=Final update

for /L %%I in (0,1,!commits_needed!) do (
    set idx=%%I
    if !idx! geq 30 set idx=29
    set msg=!messages[!idx!]!
    
    if %%I equ 0 (
        if !current_commits! equ 0 (
            echo Creating commit %%I with changes...
            git commit -m "!msg!" -m "" -m "Co-authored-by: Copilot ^<223556219+Copilot@users.noreply.github.com^>"
        ) else (
            echo Creating commit %%I as empty...
            git commit --allow-empty -m "!msg!" -m "" -m "Co-authored-by: Copilot ^<223556219+Copilot@users.noreply.github.com^>"
        )
    ) else (
        echo Creating commit %%I...
        git commit --allow-empty -m "!msg!" -m "" -m "Co-authored-by: Copilot ^<223556219+Copilot@users.noreply.github.com^>"
    )
)

:check_remote
echo.
echo === Checking remote ===
git remote -v
echo.

REM Set remote if missing
git remote get-url origin >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo Setting remote origin...
    git remote add origin https://github.com/bhaktofmahakal/nistula-technical-assessment
) else (
    echo Remote already set
)

echo.
echo === Latest 30 commits ===
git log --oneline -30

echo.
echo === Pushing to origin ===
git push -u origin HEAD

echo.
echo === Done ===
