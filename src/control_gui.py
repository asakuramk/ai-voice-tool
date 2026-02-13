import Cocoa
import objc
import subprocess
import sys
import os
import signal
from pathlib import Path
import threading

class ControlGUI(Cocoa.NSObject):
    def init(self):
        self = objc.super(ControlGUI, self).init()
        if self is None: return None
        self.engine_process = None
        return self

    def applicationDidFinishLaunching_(self, notification):
        # ウィンドウの作成
        rect = Cocoa.NSMakeRect(0, 0, 300, 150)
        self.window = Cocoa.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            rect,
            Cocoa.NSWindowStyleMaskTitled | Cocoa.NSWindowStyleMaskClosable | Cocoa.NSWindowStyleMaskMiniaturizable,
            Cocoa.NSBackingStoreBuffered,
            False
        )
        self.window.setTitle_("Aqua Voice Clone Control")
        self.window.setLevel_(Cocoa.NSNormalWindowLevel)
        self.window.center()
        self.window.setReleasedWhenClosed_(False)
        self.window.setDelegate_(self)
        
        # UIパーツの配置 (Autolayoutを使わず簡易的に)
        view = Cocoa.NSView.alloc().init()
        self.window.setContentView_(view)
        
        # ラベル
        label = Cocoa.NSTextField.labelWithString_("🌊 Aqua Voice Clone")
        label.setFont_(Cocoa.NSFont.boldSystemFontOfSize_(16))
        label.setFrame_(Cocoa.NSMakeRect(70, 100, 200, 30))
        view.addSubview_(label)
        
        # ボタン
        self.button = Cocoa.NSButton.alloc().initWithFrame_(Cocoa.NSMakeRect(50, 30, 200, 50))
        self.button.setTitle_("エンジン稼働中\n(クリックで停止)")
        self.button.setBezelStyle_(Cocoa.NSBezelStyleRegularSquare)
        self.button.setTarget_(self)
        self.button.setAction_(objc.selector(self.stopEngine, signature=b"v@:"))
        # macOSの標準ボタンに色をつけるのは少し特殊だが、ここでは標準的なスタイルで進める
        view.addSubview_(self.button)
        
        self.window.makeKeyAndOrderFront_(None)
        Cocoa.NSApp.activateIgnoringOtherApps_(True)
        
        # エンジン起動
        self.startEngine()

    def startEngine(self):
        """音声エンジンをサブプロセスとして起動"""
        try:
            # src.main を起動
            cmd = [sys.executable, "-m", "src.main"]
            project_root = str(Path(__file__).resolve().parent.parent)
            self.engine_process = subprocess.Popen(
                cmd,
                cwd=project_root
            )
            print(f"🚀 エンジンを起動しました (PID: {self.engine_process.pid})")
        except Exception as e:
            alert = Cocoa.NSAlert.alloc().init()
            alert.setMessageText_("エラー")
            alert.setInformativeText_(f"エンジン起動に失敗しました: {e}")
            alert.runModal()
            Cocoa.NSApp.terminate_(None)

    def stopEngine(self):
        """エンジンを停止してアプリを終了"""
        if self.engine_process:
            print("⏹ エンジンを停止しています...")
            try:
                # SIGINT を送ってクリーンアップさせる
                self.engine_process.send_signal(signal.SIGINT)
                # wait はブロッキングするので別スレッドで処理するか、短時間で切り上げる
                self.engine_process.wait(timeout=2)
            except:
                try: self.engine_process.kill()
                except: pass
        
        print("👋 アプリを終了します")
        Cocoa.NSApp.terminate_(None)

    def windowShouldClose_(self, sender):
        alert = Cocoa.NSAlert.alloc().init()
        alert.setMessageText_("終了")
        alert.setInformativeText_("アプリを終了し、エンジンを停止しますか？")
        alert.addButtonWithTitle_("OK")
        alert.addButtonWithTitle_("キャンセル")
        
        if alert.runModal() == Cocoa.NSAlertFirstButtonReturn:
            self.stopEngine()
            return True
        return False

def main():
    app = Cocoa.NSApplication.sharedApplication()
    delegate = ControlGUI.alloc().init()
    app.setDelegate_(delegate)
    
    # 常に最前面の設定 (Info.plistがないのでコードで設定)
    app.setActivationPolicy_(Cocoa.NSApplicationActivationPolicyRegular)
    
    app.run()

if __name__ == "__main__":
    main()
