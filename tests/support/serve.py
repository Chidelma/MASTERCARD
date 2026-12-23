import signal

from RunningApp import RunningApp

if __name__ == "__main__":
    app = RunningApp(18486)
    app.start()
    signal.signal(signal.SIGTERM, lambda *_: app.stop())
    signal.signal(signal.SIGINT, lambda *_: app.stop())
    signal.pause()
