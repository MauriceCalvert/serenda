# Dot-source this file and call Disable-QuickEdit at the start of a long setup step.
#
# With QuickEdit on (the Windows default) a click inside the console starts a text selection, and
# every program writing to that console blocks until Esc or Enter ends it: setup sits at its last
# line looking hung. PowerShell puts the window's own console mode back when it exits, so the
# change lasts exactly as long as the step that made it. A no-op when there is no console.
function Disable-QuickEdit {
    Add-Type -Namespace Serenda -Name ConsoleMode -MemberDefinition @'
[DllImport("kernel32.dll", SetLastError = true)] public static extern IntPtr GetStdHandle(int handle);
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool GetConsoleMode(IntPtr handle, out uint mode);
[DllImport("kernel32.dll", SetLastError = true)] public static extern bool SetConsoleMode(IntPtr handle, uint mode);
'@
    $quickEdit = [uint32]0x0040
    $extendedFlags = [uint32]0x0080
    $inputHandle = [Serenda.ConsoleMode]::GetStdHandle(-10)
    [uint32]$current = 0
    if (-not [Serenda.ConsoleMode]::GetConsoleMode($inputHandle, [ref]$current)) { return }
    [void][Serenda.ConsoleMode]::SetConsoleMode($inputHandle, ($current -bor $extendedFlags) -band (-bnot $quickEdit))
}
