import Cocoa
import objc
import sys
import threading

class AppDelegate(Cocoa.NSObject):
    color = None
    progress = 100.0 # 0.0 - 100.0
    
    def applicationDidFinishLaunching_(self, notification):
        screen_frame = Cocoa.NSScreen.mainScreen().frame()
        self.screen_width = screen_frame.size.width
        bar_height = 8
        rect = Cocoa.NSMakeRect(0, 0, self.screen_width, bar_height)
        
        self.window = Cocoa.NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            rect,
            Cocoa.NSWindowStyleMaskBorderless,
            Cocoa.NSBackingStoreBuffered,
            False
        )
        
        self.window.setOpaque_(False)
        self.window.setHasShadow_(False)
        self.window.setBackgroundColor_(self.color if self.color else Cocoa.NSColor.redColor())
        self.window.setLevel_(Cocoa.NSStatusWindowLevel)
        self.window.setIgnoresMouseEvents_(True)
        self.window.makeKeyAndOrderFront_(None)
        
        # 初期状態の更新
        self.update_bar_width(self.progress)
        
        # 別スレッドで標準入力を監視して進捗を更新
        self.start_stdin_monitor()

    def update_bar_width(self, percentage):
        new_width = self.screen_width * (percentage / 100.0)
        rect = self.window.frame()
        rect.size.width = new_width
        self.window.setFrame_display_(rect, True)

    def start_stdin_monitor(self):
        def monitor():
            while True:
                line = sys.stdin.readline()
                if not line: break
                try:
                    p = float(line.strip())
                    Cocoa.NSOperationQueue.mainQueue().addOperationWithBlock_(
                        lambda: self.update_bar_width(p)
                    )
                except:
                    pass
        t = threading.Thread(target=monitor, daemon=True)
        t.start()

def main():
    app = Cocoa.NSApplication.sharedApplication()
    app.setActivationPolicy_(Cocoa.NSApplicationActivationPolicyAccessory)
    
    color_arg = "red"
    if len(sys.argv) > 1:
        color_arg = sys.argv[1]
    
    delegate = AppDelegate.alloc().init()
    if color_arg == "blue":
        delegate.color = Cocoa.NSColor.colorWithCalibratedRed_green_blue_alpha_(0.0, 0.48, 1.0, 1.0)
        delegate.progress = 0.0 # 青い時は 0% から開始
    else:
        delegate.color = Cocoa.NSColor.redColor()
        delegate.progress = 100.0 # 赤い時は全幅

    app.setDelegate_(delegate)
    app.run()

if __name__ == "__main__":
    main()
