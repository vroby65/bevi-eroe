# Licenze dei componenti inclusi

L’edizione portatile di Bevi, eroe! usa le librerie dinamiche di Qt 6.8.3 e PySide6 6.8.3 distribuite con i pacchetti ufficiali di Qt per Python. I testi di licenza si trovano in `_internal/risorse/` su Windows e Linux e in `Contents/Resources/risorse/` dentro l’app macOS. Si possono sostituire le librerie con versioni compatibili in `_internal/` o in `Contents/Frameworks/` su macOS e usare strumenti di analisi per eseguire il debug delle proprie modifiche. Su macOS, dopo aver modificato il pacchetto, applica una firma locale con `codesign --force --deep --sign - Bevi-Eroe.app`.

- [Sorgenti Qt 6.8.3](https://download.qt.io/archive/qt/6.8/6.8.3/single/)
- [Sorgenti PySide6 e Shiboken 6.8.3](https://code.qt.io/cgit/pyside/pyside-setup.git/tag/?h=v6.8.3)
- [Licenze dei componenti di Qt per Python](https://doc.qt.io/qtforpython-6.8/licenses.html)
- [Attribuzioni dei componenti di terze parti di Qt](https://doc.qt.io/qt-6.8/licenses-used-in-qt.html)
- [Sorgenti FFmpeg 7.1, incluso nelle librerie audio di Qt](https://ffmpeg.org/releases/ffmpeg-7.1.tar.xz)
- [Sorgenti e licenza del carattere DejaVu Sans](https://github.com/dejavu-fonts/dejavu-fonts/tree/version_2_37)
