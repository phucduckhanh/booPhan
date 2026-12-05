"""Drive the production modal dialog and resource on Windows. No disk APIs."""
import itertools
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def verify():
    output = ROOT / 'build/preview'
    output.mkdir(parents=True, exist_ok=True)
    source = ROOT / 'Ventoy2Disk/Ventoy2Disk'
    with tempfile.TemporaryDirectory(prefix='boophan-yes-') as tmp:
        work = Path(tmp)
        for name in ('YesDialog.c', 'resource.h', 'Ventoy2Disk.rc'):
            shutil.copyfile(source / name, work / name)
        shutil.copytree(source / 'Res', work / 'Res')
        (work/'Ventoy2Disk.h').write_text('/* No disk operations linked in this fixture. */\n')
        (work/'Language.h').write_text('''
#define STR_INSTALL_YES_TIP1 1
#define STR_INSTALL_YES_TIP2 2
#define STR_BTN_OK 3
#define STR_BTN_CANCEL 4
static const wchar_t *TestLabel(int id) {
    switch(id) {case 1:return L"Warning: Data will be lost!";
    case 2:return L"Enter YES to confirm.";case 3:return L"OK";default:return L"Cancel";}
}
#define _G(id) TestLabel(id)
''')
        (work/'fixture.c').write_text(r'''
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "resource.h"
extern BOOL g_InputYes;
extern INT_PTR CALLBACK YesDialogProc(HWND,UINT,WPARAM,LPARAM);
static const char *Word;
static int Failed, Stage, Cancel, Capture;
static UINT_PTR Timer;
#define CHECK(x) do {if(!(x)) {fprintf(stderr,"FAILED line %d\n",__LINE__);Failed=1;}} while(0)
static void Screenshot(HWND w) {
    RECT r; HDC screen,dc;HBITMAP bitmap,previous;BITMAPINFO info={0};BYTE *pixels;DWORD bytes;
    BITMAPFILEHEADER header={0};FILE *file;
    GetWindowRect(w,&r); screen=GetDC(NULL);dc=CreateCompatibleDC(screen);
    bitmap=CreateCompatibleBitmap(screen,r.right-r.left,r.bottom-r.top);previous=SelectObject(dc,bitmap);
    CHECK(PrintWindow(w,dc,0));
    SelectObject(dc,previous);
    info.bmiHeader.biSize=sizeof(BITMAPINFOHEADER); info.bmiHeader.biWidth=r.right-r.left;
    info.bmiHeader.biHeight=r.bottom-r.top;info.bmiHeader.biPlanes=1;info.bmiHeader.biBitCount=32;
    bytes=info.bmiHeader.biWidth*info.bmiHeader.biHeight*4; pixels=malloc(bytes);
    CHECK(pixels!=NULL);
    if(pixels) {
        CHECK(GetDIBits(dc,bitmap,0,info.bmiHeader.biHeight,pixels,&info,DIB_RGB_COLORS));
        header.bfType=0x4d42;header.bfOffBits=sizeof(header)+sizeof(info.bmiHeader);header.bfSize=header.bfOffBits+bytes;
        file=fopen("Windows-YES-enabled.bmp","wb");CHECK(file!=NULL);
        if(file) {fwrite(&header,sizeof(header),1,file);fwrite(&info.bmiHeader,sizeof(info.bmiHeader),1,file);fwrite(pixels,bytes,1,file);fclose(file);}
        free(pixels);
    }
    DeleteDC(dc);DeleteObject(bitmap);ReleaseDC(NULL,screen);
}
static void CALLBACK Drive(HWND unused,UINT msg,UINT_PTR id,DWORD ticks) {
    HWND w=GetActiveWindow(), edit,ok; char text[64];
    (void)unused;(void)msg;(void)id;(void)ticks;
    if(++Stage>40) {Failed=1;KillTimer(NULL,Timer);if(w)EndDialog(w,-1);PostQuitMessage(1);return;}
    if(!w || !(edit=GetDlgItem(w,IDC_YES_EDIT1)))return;
    ok=GetDlgItem(w,ID_YES_OK);KillTimer(NULL,Timer);
    CHECK(GetFocus()==edit);CHECK(!IsWindowEnabled(ok));CHECK(!g_InputYes);
    GetWindowTextA(edit,text,sizeof(text));CHECK(!text[0]);
    CHECK(SendMessage(edit,EM_GETLIMITTEXT,0,0)==63);
    SetWindowTextA(edit,Word);CHECK(IsWindowEnabled(ok));
    SetWindowTextA(edit,"");CHECK(!IsWindowEnabled(ok));
    SetWindowTextA(edit,"YES!");CHECK(!IsWindowEnabled(ok));
    SendMessage(w,WM_COMMAND,MAKEWPARAM(ID_YES_OK,BN_CLICKED),(LPARAM)ok);
    CHECK(IsWindow(w));CHECK(!g_InputYes);
    SetWindowTextA(edit,Word);CHECK(IsWindowEnabled(ok));
    if(Capture)Screenshot(w);
    SendMessage(w,WM_COMMAND,MAKEWPARAM(Cancel?ID_YES_CANCEL:ID_YES_OK,BN_CLICKED),0);
}
int main(int argc,char **argv) {
    INT_PTR result;
    if(argc!=3)return 2;
    Word=argv[1];Cancel=atoi(argv[2]);Capture=!Cancel && !strcmp(Word,"YES");
    Timer=SetTimer(NULL,0,150,Drive);CHECK(Timer);
    result=DialogBoxParam(GetModuleHandle(NULL),MAKEINTRESOURCE(IDD_DIALOG3),NULL,YesDialogProc,(LPARAM)L"Test USB - no disks accessed");
    KillTimer(NULL,Timer);
    CHECK(result==(Cancel?0:IDOK));CHECK(g_InputYes==!Cancel);
    return Failed;
}
''')
        vswhere = Path(os.environ['ProgramFiles(x86)'])/'Microsoft Visual Studio/Installer/vswhere.exe'
        vs = subprocess.check_output([str(vswhere), '-latest', '-property', 'installationPath'], text=True).strip()
        (work/'compile.cmd').write_text('@echo off\ncall "'+vs+'\\Common7\\Tools\\VsDevCmd.bat" -host_arch=x64 -arch=x86 >nul\n'
            'if errorlevel 1 exit /b 1\nrc /nologo Ventoy2Disk.rc\nif errorlevel 1 exit /b 1\n'
            'cl /nologo /W3 /DUNICODE /D_UNICODE fixture.c YesDialog.c Ventoy2Disk.res /Fe:fixture.exe /link user32.lib gdi32.lib\n'
            'if errorlevel 1 exit /b 1\n')
        subprocess.run(['cmd','/c','compile.cmd'],cwd=work,check=True)
        results=[]
        for letters in itertools.product(*[(c.lower(),c.upper()) for c in 'yes']):
            word=''.join(letters)
            subprocess.run([str(work/'fixture.exe'),word,'0'],cwd=output,check=True,timeout=15)
            results.append(word+': enabled, invalid/clear disabled, exactly one confirmation')
        subprocess.run([str(work/'fixture.exe'),'YES','1'],cwd=output,check=True,timeout=15)
        results.append('Cancel: no confirmation; initial edit empty and focused in all cases')
        (output/'Windows-YES-test.txt').write_text('\n'.join(results)+'\n')
        print('\n'.join(results))


if __name__ == '__main__':
    verify()
