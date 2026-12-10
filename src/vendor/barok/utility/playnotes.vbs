Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "<barok>"
WshShell.Run """.venv\Scripts\pythonw.exe"" -m source.utility.playnotes """ & WScript.Arguments(0) & """", 0, False
