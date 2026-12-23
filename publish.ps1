# 홈페이지 새로 만들고 올리기. 패치할 때 apply-patches.ps1 이 부름. 손으로: powershell -ExecutionPolicy Bypass -File E:\FiveM\homepage\publish.ps1
$env:PYTHONIOENCODING = 'utf-8'; $env:GIT_TERMINAL_PROMPT = '0'
Set-Location -LiteralPath $PSScriptRoot
python build.py;        if ($LASTEXITCODE) { 'WARN homepage: build.py 실패 - 올리지 않음'; exit 1 }
python update-rules.py; if ($LASTEXITCODE) { 'WARN homepage: update-rules.py 실패 - 올리지 않음'; exit 1 }
python update-shop.py;  if ($LASTEXITCODE) { 'WARN homepage: update-shop.py 실패 - 올리지 않음'; exit 1 } # [#1375] 상점 칸 = 게임 설정에서
python ..\tools\tests\texts_match.py --pages; if ($LASTEXITCODE) { 'WARN homepage: ESC·디코·홈페이지 글이 서로 달라 올리지 않음 (위 실패 줄을 고친 뒤 publish.ps1 다시)'; exit 1 } # [#1379 사용자 12-23]
git add -A
git diff --cached --quiet
if ($LASTEXITCODE) { git commit -q -m '홈페이지 소식 갱신' }
git push -q origin main
if ($LASTEXITCODE) { 'WARN homepage: push 실패 (나중에 publish.ps1 다시 실행)'; exit 1 }
'homepage: 올림 (1~2분 뒤 보임)'
