%USERPROFILE%\AppData\Local\Android\Sdk\platform-tools\adb.exe push "%~dp0..\build\dlpc" /data/local/tmp/
%USERPROFILE%\AppData\Local\Android\Sdk\platform-tools\adb.exe shell chmod +x /data/local/tmp/dlpc
%USERPROFILE%\AppData\Local\Android\Sdk\platform-tools\adb.exe shell ./data/local/tmp/dlpc