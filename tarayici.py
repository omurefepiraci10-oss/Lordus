import sys
import json
import os
from datetime import datetime
from PyQt6.QtWidgets import *
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QColor, QKeySequence, QShortcut, QPalette

class Tarayici(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.ayarlar_dosyasi = "ayarlar.json"
        self.gecmis_dosyasi = "gecmis.json"
        self.yer_imleri_dosyasi = "yer_imleri.json"
        
        self.varsayilan_ayarlar = {
            "pencere_genislik": 1400,
            "pencere_yukseklik": 900,
            "ana_sayfa": "about:blank", # BAŞLANGIÇTA BOŞ SAYFA
            "arama_motoru": "https://www.google.com/search?q=",
            "yazi_tipi": "Segoe UI",
            "yazi_boyutu": 13,
            "buton_sekil": "yuvarlak",
            "buton_efekt": "golge",
            "buton_boyut": "normal",
            "kenarlik_kalinlik": 2,
            "kenarlik_renk": "#ff69b4",
            "seffaflik": 1.0,
            "gecmis_limit": 100,
            "yeni_sekme_sayfa": "about:blank", # YENİ SEKME DE BOŞ
            "durum_cubugu": True,
            "ilerleme_cubugu": True,
            "sekme_kapatma_uyari": False,
            "navigasyon_butonlari": True,
            "yenile_butonu": True,
            "ev_butonu": True,
            "git_butonu": True,
            "yer_imi_butonu": True,
            "menu_butonu": True,
            "adres_cubugu_ikon": True,
            "fare_efekt": True
        }
        
        self.ayarlar = {}
        self.yer_imleri = []
        self.gecmis = []
        
        self.ayarlari_yukle()
        self.pencere_ayarla()
        self.arayuz_olustur()
        # Not: Kısayollar fonksiyonunu kodunun devamında olduğunu varsayarak çağırdım
        if hasattr(self, 'kisayollar_olustur'):
            self.kisayollar_olustur()

    def ayarlari_yukle(self):
        try:
            if os.path.exists(self.ayarlar_dosyasi):
                with open(self.ayarlar_dosyasi, "r", encoding="utf-8") as f:
                    kayitli = json.load(f)
                    self.ayarlar = {**self.varsayilan_ayarlar, **kayitli}
            else:
                self.ayarlar = self.varsayilan_ayarlar.copy()
        except:
            self.ayarlar = self.varsayilan_ayarlar.copy()
        
        # Diğer dosyaları yükle (Geçmiş ve Yer imleri)
        for dosya, liste_adi in [(self.gecmis_dosyasi, 'gecmis'), (self.yer_imleri_dosyasi, 'yer_imleri')]:
            try:
                if os.path.exists(dosya):
                    with open(dosya, "r", encoding="utf-8") as f:
                        setattr(self, liste_adi, json.load(f))
            except:
                setattr(self, liste_adi, [])

    def pencere_ayarla(self):
        self.setWindowTitle("💗 Lordus Browser")
        # TAM EKRAN BAŞLAT
        self.showMaximized() 
        
        if self.ayarlar["seffaflik"] < 1.0:
            self.setWindowOpacity(self.ayarlar["seffaflik"])

    def buton_stili(self):
        # Senin mevcut buton stilin harika, aynen korundu
        padding = {"kucuk": "6px 10px", "normal": "8px 14px", "buyuk": "12px 18px"}.get(self.ayarlar["buton_boyut"], "8px 14px")
        border_radius = {"yuvarlak": "20px", "kare": "4px", "oval": "15px"}.get(self.ayarlar["buton_sekil"], "20px")
        
        return f"""
            QPushButton {{
                background-color: #ff69b4;
                color: white;
                border: none;
                padding: {padding};
                border-radius: {border_radius};
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #ff1493;
            }}
        """

    def arayuz_olustur(self):
        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana_duzen = QVBoxLayout(merkez)
        ana_duzen.setSpacing(0)
        ana_duzen.setContentsMargins(0, 0, 0, 0)
        
        # PEMBE TEMA ARKA PLAN
        merkez.setStyleSheet("background-color: #ffe4e9;")
        
        # TOOLBAR
        ust_toolbar = QWidget()
        ust_toolbar.setStyleSheet(f"background-color: #ffb6c1; border-bottom: 2px solid #ff69b4;")
        ust_duzen = QHBoxLayout(ust_toolbar)
        
        # Navigasyon Butonları
        self.btn_geri = QPushButton("◀")
        self.btn_geri.setStyleSheet(self.buton_stili())
        self.btn_geri.clicked.connect(self.geri)
        
        self.btn_ileri = QPushButton("▶")
        self.btn_ileri.setStyleSheet(self.buton_stili())
        self.btn_ileri.clicked.connect(self.ileri)
        
        ust_duzen.addWidget(self.btn_geri)
        ust_duzen.addWidget(self.btn_ileri)

        # ADRES ÇUBUĞU (GOOGLE TEMALI)
        self.adres = QLineEdit()
        self.adres.setPlaceholderText("💗 Buradan Google'da ara veya URL yaz...")
        self.adres.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 2px solid #ff69b4;
                border-radius: 15px;
                padding: 8px 15px;
                color: #ff1493;
                font-size: 14px;
            }
        """)
        self.adres.returnPressed.connect(self.git)
        ust_duzen.addWidget(self.adres)
        
        ana_duzen.addWidget(ust_toolbar)

        # SEKMELER
        self.sekmeler = QTabWidget()
        self.sekmeler.setTabsClosable(True)
        self.sekmeler.tabCloseRequested.connect(self.sekme_kapat)
        self.sekmeler.setStyleSheet("""
            QTabBar::tab {
                background: #ffc0cb;
                color: #d02090;
                padding: 8px 20px;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }
            QTabBar::tab:selected {
                background: #ff69b4;
                color: white;
            }
        """)
        ana_duzen.addWidget(self.sekmeler)

        # İLK SEKME
        self.yeni_sekme(self.ayarlar["ana_sayfa"])

    def yeni_sekme(self, url=None):
        if url is None: url = "about:blank"
        web = QWebEngineView()
        web.setUrl(QUrl(url))
        web.urlChanged.connect(lambda u, w=web: self.url_guncelle(w, u))
        
        index = self.sekmeler.addTab(web, "💗 Yeni Sekme")
        self.sekmeler.setCurrentIndex(index)
        return web

    def git(self):
        # AKILLI ADRES ÇUBUĞU MANTIĞI
        metin = self.adres.text().strip()
        if not metin: return
        
        if "." in metin and " " not in metin:
            if not metin.startswith("http"):
                url = "https://" + metin
            else:
                url = metin
        else:
            # Sadece kelime yazıldıysa Google'da ara
            url = self.ayarlar["arama_motoru"] + metin.replace(" ", "+")
        
        self.sekmeler.currentWidget().setUrl(QUrl(url))

    def url_guncelle(self, web, url):
        if self.sekmeler.currentWidget() == web:
            self.adres.setText(url.toString())

    def geri(self): self.sekmeler.currentWidget().back()
    def ileri(self): self.sekmeler.currentWidget().forward()
    
    def sekme_kapat(self, index):
        if self.sekmeler.count() > 1:
            self.sekmeler.removeTab(index)
        else:
            self.sekmeler.currentWidget().setUrl(QUrl("about:blank"))

# UYGULAMAYI BAŞLAT
if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Tarayici()
    pencere.show()
    sys.exit(app.exec())