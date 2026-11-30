"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

About dialog: product identity, author attribution, copyright.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from .. import branding
from ..i18n import language, tr
from ..paths import resource


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("about")); self.setMinimumWidth(460)
        lang = language()
        v = QVBoxLayout(self); v.setContentsMargins(28, 24, 28, 20); v.setSpacing(8)
        logo = QLabel(); logo.setAlignment(Qt.AlignCenter)
        logo.setPixmap(QPixmap(str(resource("assets", "icons", "app_256.png"))).scaled(96, 96, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        name = QLabel(branding.APP_NAME); name.setObjectName("title"); name.setAlignment(Qt.AlignCenter)
        ver = QLabel(f"{tr('version')} {branding.VERSION}"); ver.setObjectName("muted"); ver.setAlignment(Qt.AlignCenter)
        by = QLabel(f"<div style='text-align:center'><span style='color:#94a3b8'>{tr('developed_by')}</span><br>"
                    f"<b style='font-size:13pt'>{branding.AUTHOR_FA} | {branding.COMPANY}</b></div>")
        by.setAlignment(Qt.AlignCenter)
        web = QLabel(f"<div style='text-align:center'><span style='color:#94a3b8'>{tr('website')}</span><br>"
                     f"<a style='color:#60a5fa;text-decoration:none' href='{branding.URL}'>{branding.HOST}</a></div>")
        web.setOpenExternalLinks(True); web.setAlignment(Qt.AlignCenter)
        cp = QLabel("<br>".join(branding.copyright_lines(lang)))
        cp.setAlignment(Qt.AlignCenter); cp.setObjectName("muted")
        priv = QLabel(f"{tr('privacy1')}<br>{tr('privacy2')}"); priv.setObjectName("faint"); priv.setAlignment(Qt.AlignCenter); priv.setWordWrap(True)
        tp = QLabel(tr("third_party")); tp.setObjectName("faint"); tp.setAlignment(Qt.AlignCenter); tp.setWordWrap(True)
        close = QPushButton(tr("close")); close.setObjectName("primary"); close.clicked.connect(self.accept); close.setDefault(True)
        row = QHBoxLayout(); row.addStretch(1); row.addWidget(close); row.addStretch(1)
        for w in (logo, name, ver):
            v.addWidget(w)
        v.addSpacing(6); v.addWidget(by); v.addSpacing(4); v.addWidget(web); v.addSpacing(8)
        v.addWidget(cp); v.addSpacing(6); v.addWidget(priv); v.addWidget(tp); v.addSpacing(10); v.addLayout(row)
