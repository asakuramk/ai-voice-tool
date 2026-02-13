import os
import sys
import signal
import time
from pathlib import Path

from . import config

# PID ファイルの保存場所
PID_FILE = config.PID_FILE

def kill_existing_instance():
    """既に実行中のインスタンスがあれば終了させる。"""
    if not PID_FILE.exists():
        return

    try:
        with open(PID_FILE, "r") as f:
            old_pid = int(f.read().strip())
        
        # プロセスが存在するか確認
        os.kill(old_pid, 0)
        
        # 存在する場合、終了を試みる
        print(f"⚠️  既存のインスタンス (PID: {old_pid}) を検出しました。終了させます...")
        os.kill(old_pid, signal.SIGTERM)
        
        # 終了を少し待つ
        for _ in range(10):
            time.sleep(0.2)
            try:
                os.kill(old_pid, 0)
            except OSError:
                print("✅ 既存のインスタンスを正常に終了しました。")
                break
        else:
            # それでも終わらない場合は強制終了
            print("⚠️  強制終了を実行します...")
            os.kill(old_pid, signal.SIGKILL)
            
    except (OSError, ValueError):
        # プロセスが存在しない、またはファイルが壊れている場合は無視
        pass
    finally:
        if PID_FILE.exists():
            PID_FILE.unlink()

def save_current_pid():
    """現在のプロセス ID を保存する。"""
    try:
        with open(PID_FILE, "w") as f:
            f.write(str(os.getpid()))
    except Exception as e:
        print(f"⚠️  PID ファイルの保存に失敗しました: {e}")

def cleanup_pid():
    """PID ファイルを削除する。"""
    if PID_FILE.exists():
        try:
            PID_FILE.unlink()
        except Exception:
            pass
