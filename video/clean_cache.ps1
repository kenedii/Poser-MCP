$d="C:\Users\kenedi\Documents\Poser\14\RenderCache"
while($true){ Get-ChildItem $d -Force -File -EA SilentlyContinue | ? { $_.LastWriteTime -lt (Get-Date).AddSeconds(-60) } | Remove-Item -Force -EA SilentlyContinue; Start-Sleep 20 }
