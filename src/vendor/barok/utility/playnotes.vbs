Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "D:\projects\Barok\barok"
WshShell.Run """.venv\Scripts\pythonw.exe"" -m source.utility.playnotes """ & WScript.Arguments(0) & """", 0, False
