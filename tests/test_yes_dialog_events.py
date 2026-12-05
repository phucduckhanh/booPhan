"""Exercise the actual dialog procedure, including EN_CHANGE, without disks.

The previous validator-only check missed a permanently disabled OK button.
Win32 calls are stubbed; the complete production procedure remains unchanged.
A native Windows modal-dialog test separately checks real controls/resources.
"""
import ctypes
import itertools
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class YesDialogEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.addClassCleanup(cls.tmp.cleanup)
        p = Path(cls.tmp.name)
        source = (ROOT/'Ventoy2Disk/Ventoy2Disk/YesDialog.c').read_text(encoding='utf-16')
        source = re.sub(r'^#include[^\n]*\n', '', source, flags=re.M)
        ids = (ROOT/'Ventoy2Disk/Ventoy2Disk/resource.h').read_text(encoding='utf-16')
        constants = '\n'.join(re.findall(r'^#define\s+(?:IDC_YES_\w+|ID_YES_\w+)\s+\d+', ids, re.M))
        code = r'''
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <strings.h>
typedef void *HWND; typedef void *HANDLE; typedef void *HFONT;
typedef void *HDC; typedef void *HBRUSH; typedef const char *LPCTSTR;
typedef int BOOL; typedef void VOID; typedef char CHAR;
typedef unsigned int UINT; typedef unsigned short WORD;
typedef uintptr_t WPARAM; typedef intptr_t LPARAM; typedef intptr_t INT_PTR; typedef intptr_t LRESULT;
#define CALLBACK
#define TRUE 1
#define FALSE 0
#define WM_COMMAND 273
#define WM_INITDIALOG 272
#define WM_CLOSE 16
#define WM_CTLCOLORSTATIC 312
#define WM_SETFONT 48
#define EM_SETLIMITTEXT 197
#define EN_CHANGE 768
#define BN_CLICKED 0
#define IDOK 1
#define IDCANCEL 2
#define FW_BOLD 700
#define ANSI_CHARSET 0
#define OUT_DEFAULT_PRECIS 0
#define CLIP_DEFAULT_PRECIS 0
#define DEFAULT_QUALITY 0
#define DEFAULT_PITCH 0
#define FF_SWISS 0
#define TRANSPARENT 1
#define HOLLOW_BRUSH 5
#define RGB(r,g,b) 0
#define TEXT(s) s
#define _G(x) "test label"
#define _stricmp strcasecmp
#define HIWORD(x) ((WORD)(((uintptr_t)(x)>>16)&65535))
#define LOWORD(x) ((WORD)((uintptr_t)(x)&65535))
'''+constants+r'''
static char entered[256];
static int enabled, ended, result, focus, edit_limit;
INT_PTR CALLBACK YesDialogProc(HWND, UINT, WPARAM, LPARAM);
static HWND GetDlgItem(HWND w, int id) { (void)w; return (HWND)(uintptr_t)id; }
static BOOL EnableWindow(HWND w, BOOL on) { if((uintptr_t)w==ID_YES_OK) enabled=on; return 1; }
static HWND SetFocus(HWND w) { focus=(int)(uintptr_t)w; return w; }
static int GetWindowTextA(HWND w, char *out, int n) {
    (void)w; int len=(int)strlen(entered); if(len>=n)len=n-1;
    memcpy(out,entered,len);out[len]=0;return len;
}
static BOOL SetWindowText(HWND w, const char *s) {
    if((uintptr_t)w==IDC_YES_EDIT1) {
        size_t n=strlen(s); if(n>=sizeof(entered))n=sizeof(entered)-1;
        memcpy(entered,s,n);entered[n]=0;
        YesDialogProc((HWND)1,WM_COMMAND,((WPARAM)EN_CHANGE<<16)|IDC_YES_EDIT1,(LPARAM)w);
    }
    return 1;
}
static BOOL EndDialog(HWND w, intptr_t value) {(void)w;ended++;result=(int)value;return 1;}
static HFONT CreateFont(int size, ...) {(void)size;return NULL;}
static int SetBkMode(HDC d,int m) {(void)d;(void)m;return 0;}
static int SetTextColor(HDC d,int c) {(void)d;(void)c;return 0;}
static void *GetStockObject(int n) {(void)n;return NULL;}
static LRESULT SendMessage(HWND w, UINT m, WPARAM a, LPARAM b) {
    if(m==EM_SETLIMITTEXT)edit_limit=(int)a;
    if((uintptr_t)w==1 && m==WM_CLOSE)return YesDialogProc(w,m,a,b);
    return 0;
}
'''+source+r'''
int init_dialog(void) {
    entered[0]=0;enabled=1;ended=0;result=-1;focus=0;edit_limit=0;
    return (int)YesDialogProc((HWND)1,WM_INITDIALOG,0,(LPARAM)"Test USB - no disk access");
}
int type_text(const char*s) {SetWindowText((HWND)IDC_YES_EDIT1,s);return enabled;}
int click_ok(void) {YesDialogProc((HWND)1,WM_COMMAND,ID_YES_OK,0);return ended;}
int cancel_dialog(void) {YesDialogProc((HWND)1,WM_COMMAND,ID_YES_CANCEL,0);return ended;}
int get_result(void) {return result;}
int is_confirmed(void) {return g_InputYes;}
int edit_focused(void) {return focus==IDC_YES_EDIT1;}
int get_limit(void) {return edit_limit;}
'''
        (p/'events.c').write_text(code)
        subprocess.run(['cc','-shared','-fPIC','-std=gnu99','-Wall',str(p/'events.c'),'-o',str(p/'events.so')],check=True)
        cls.lib=ctypes.CDLL(str(p/'events.so'));cls.lib.type_text.argtypes=[ctypes.c_char_p]

    def test_initially_empty_disabled_and_focused(self):
        self.assertEqual(self.lib.init_dialog(),0)
        self.assertEqual(self.lib.is_confirmed(),0)
        self.assertEqual(self.lib.edit_focused(),1)
        self.assertEqual(self.lib.get_limit(),63)
        self.assertEqual(self.lib.type_text(b''),0)

    def test_all_eight_case_variants_enable_and_confirm_once(self):
        for letters in itertools.product(*[(c.lower(),c.upper()) for c in 'yes']):
            word=''.join(letters).encode()
            with self.subTest(word=word):
                self.lib.init_dialog()
                self.assertEqual(self.lib.type_text(word),1)
                self.assertEqual(self.lib.click_ok(),1)
                self.assertEqual(self.lib.get_result(),1)
                self.assertEqual(self.lib.is_confirmed(),1)

    def test_deleting_or_replacing_valid_text_disables_ok(self):
        for invalid in (b'',b'Y',b'YE',b' YES',b'YES ',b'YES!',b'YES'+b'x'*80):
            with self.subTest(invalid=invalid):
                self.lib.init_dialog();self.assertEqual(self.lib.type_text(b'YES'),1)
                self.assertEqual(self.lib.type_text(invalid),0)
                self.assertEqual(self.lib.click_ok(),0)
                self.assertEqual(self.lib.is_confirmed(),0)
                self.assertEqual(self.lib.edit_focused(),1)

    def test_cancel_does_not_confirm_even_with_valid_text(self):
        self.lib.init_dialog();self.lib.type_text(b'YES');self.assertEqual(self.lib.cancel_dialog(),1)
        self.assertEqual(self.lib.is_confirmed(),0)
        self.assertEqual(self.lib.get_result(),0)


if __name__=='__main__': unittest.main()
