#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
import json
import requests
import subprocess
from datetime import datetime
from colorama import init, Fore, Back, Style
import shutil
from pathlib import Path

# Gerekli kütüphaneleri kontrol et ve yükle
required_modules = {
    'yt_dlp': 'yt-dlp',
    'tqdm': 'tqdm',
    'bs4': 'beautifulsoup4',
}

for module, package in required_modules.items():
    try:
        __import__(module)
    except ImportError:
        print(f"{Fore.YELLOW}[*] {package} yükleniyor...{Fore.RESET}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

import yt_dlp
from tqdm import tqdm
from bs4 import BeautifulSoup

init(autoreset=True)

class FileExplorer:
    """Dahili dosya gezgini sınıfı"""
    
    def __init__(self):
        self.storage_path = "/storage/emulated/0"
        self.termux_home = os.path.expanduser("~")
        
        if os.path.exists(self.storage_path):
            self.current_path = self.storage_path
        else:
            self.current_path = self.termux_home
        
        self.quick_access = {
            "1": "/storage/emulated/0",
            "2": "/storage/emulated/0/Download",
            "3": "/storage/emulated/0/DCIM",
            "4": "/storage/emulated/0/Pictures",
            "5": "/storage/emulated/0/Music",
            "6": "/storage/emulated/0/Movies",
        }
        
        self.icons = {
            'folder': '📁',
            'video': '🎬',
            'audio': '🎵',
            'image': '🖼️',
            'document': '📄',
            'unknown': '📎'
        }
    
    def get_file_icon(self, filename, is_dir=False):
        if is_dir:
            return self.icons['folder']
        
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        
        if ext in ['mp4', 'avi', 'mkv', 'mov', 'wmv', 'flv', 'webm']:
            return self.icons['video']
        elif ext in ['mp3', 'wav', 'flac', 'm4a', 'aac', 'ogg']:
            return self.icons['audio']
        elif ext in ['jpg', 'jpeg', 'png', 'gif', 'bmp']:
            return self.icons['image']
        elif ext in ['pdf', 'doc', 'docx', 'txt']:
            return self.icons['document']
        else:
            return self.icons['unknown']
    
    def format_size(self, size):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f}{unit}"
            size /= 1024.0
        return f"{size:.1f}TB"
    
    def list_directory(self, filter_type=None):
        try:
            items = []
            for item in os.listdir(self.current_path):
                if item.startswith('.'):
                    continue
                
                item_path = os.path.join(self.current_path, item)
                
                try:
                    is_dir = os.path.isdir(item_path)
                    size = 0 if is_dir else os.path.getsize(item_path)
                    
                    if filter_type == 'video' and not is_dir:
                        if not any(item.lower().endswith(ext) for ext in ['.mp4', '.avi', '.mkv']):
                            continue
                    
                    items.append({
                        'name': item,
                        'path': item_path,
                        'is_dir': is_dir,
                        'size': size,
                        'icon': self.get_file_icon(item, is_dir)
                    })
                except:
                    continue
            
            items.sort(key=lambda x: (not x['is_dir'], x['name'].lower()))
            return items
        except:
            return []
    
    def navigate_to(self, path):
        if os.path.exists(path) and os.path.isdir(path):
            try:
                os.listdir(path)
                self.current_path = path
                return True
            except:
                return False
        return False
    
    def go_up(self):
        parent = os.path.dirname(self.current_path)
        if parent and parent != self.current_path:
            self.current_path = parent
            return True
        return False
    
    def show_file_browser(self, title="DOSYA SEÇİCİ", select_folder=False, filter_type=None):
        while True:
            os.system('clear')
            print(f"{Fore.CYAN}╔{'═' * 58}╗")
            print(f"║{title:^58}║")
            print(f"╚{'═' * 58}╝{Fore.RESET}")
            
            display_path = self.current_path
            if len(display_path) > 50:
                display_path = "..." + display_path[-47:]
            
            print(f"\n{Fore.YELLOW}📍 Konum: {display_path}{Fore.RESET}")
            print(f"{Fore.CYAN}{'─' * 60}{Fore.RESET}")
            
            items = self.list_directory(filter_type)
            
            if not items:
                print(f"{Fore.YELLOW}[Dizin boş]{Fore.RESET}")
            else:
                for i, item in enumerate(items[:20], 1):
                    icon = item['icon']
                    name = item['name'][:40]
                    
                    if item['is_dir']:
                        print(f"{Fore.YELLOW}[{i:2}]{Fore.RESET} {icon} {Fore.CYAN}{name}/{Fore.RESET}")
                    else:
                        size_str = self.format_size(item['size'])
                        print(f"{Fore.YELLOW}[{i:2}]{Fore.RESET} {icon} {name} {Fore.GREEN}({size_str}){Fore.RESET}")
            
            print(f"\n{Fore.CYAN}{'─' * 60}{Fore.RESET}")
            print(f"{Fore.YELLOW}[..]{Fore.RESET} Üst Dizin  {Fore.YELLOW}[Q]{Fore.RESET} Hızlı Erişim")
            
            if select_folder:
                print(f"{Fore.GREEN}[OK]{Fore.RESET} Bu Klasörü Seç")
            
            print(f"{Fore.RED}[X]{Fore.RESET} İptal")
            
            choice = input(f"\n{Fore.GREEN}Seçim: {Fore.RESET}").strip().lower()
            
            if choice == 'x':
                return None
            elif choice == '..':
                self.go_up()
            elif choice == 'q':
                print("\nHızlı Erişim:")
                for key, path in self.quick_access.items():
                    print(f"[{key}] {path}")
                q_choice = input("Seçim: ")
                if q_choice in self.quick_access:
                    self.navigate_to(self.quick_access[q_choice])
            elif choice == 'ok' and select_folder:
                return self.current_path
            elif choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(items):
                    item = items[idx]
                    if item['is_dir']:
                        self.navigate_to(item['path'])
                    else:
                        if not select_folder:
                            return item['path']


class TermuxMediaDownloader:
    def __init__(self):
        self.version = "5.0 FINAL"
        self.file_explorer = FileExplorer()
        self.download_path = "/storage/emulated/0/Download/TermuxDownloads"
        self.history_file = "download_history.json"
        self.config_file = "config.json"
        self.cookie_file = "cookies.txt"
        
        self.init_config()
    
    def init_config(self):
        """Yapılandırma dosyasını başlat"""
        if not os.path.exists(self.download_path):
            try:
                os.makedirs(self.download_path, exist_ok=True)
            except:
                self.download_path = os.path.expanduser("~/Downloads")
                os.makedirs(self.download_path, exist_ok=True)
    
    def clear_screen(self):
        os.system('clear')
    
    def show_banner(self):
        self.clear_screen()
        print(f"""{Fore.CYAN}
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║  ████████╗███╗   ███╗██████╗     v{self.version}              ║
║  ╚══██╔══╝████╗ ████║██╔══██╗                             ║
║     ██║   ██╔████╔██║██║  ██║    DOWNLOADER               ║
║     ██║   ██║╚██╔╝██║██║  ██║                             ║
║     ██║   ██║ ╚═╝ ██║██████╔╝    +18 BYPASS               ║
║     ╚═╝   ╚═╝     ╚═╝╚═════╝                              ║
║                                                            ║
║            TERMUX MEDIA DOWNLOADER ULTIMATE               ║
╚════════════════════════════════════════════════════════════╝

{Fore.GREEN}✓ Yaş Kısıtlaması Otomatik Bypass
✓ 1000+ Site Desteği
✓ Dahili Dosya Gezgini{Fore.RESET}

{Fore.YELLOW}📁 İndirme Klasörü: {self.download_path}{Fore.RESET}
""")
    
    def show_menu(self):
        print(f"""
{Fore.CYAN}═══════════════════════════════════════════{Fore.RESET}
{Fore.GREEN}           ANA MENÜ{Fore.RESET}
{Fore.CYAN}═══════════════════════════════════════════{Fore.RESET}

{Fore.YELLOW}[1]{Fore.RESET}  📹 Video İndir
{Fore.YELLOW}[2]{Fore.RESET}  🎵 MP3 İndir  
{Fore.YELLOW}[3]{Fore.RESET}  📋 Playlist İndir
{Fore.YELLOW}[4]{Fore.RESET}  🔄 Toplu İndirme
{Fore.YELLOW}[5]{Fore.RESET}  📸 Instagram İndirici
{Fore.YELLOW}[6]{Fore.RESET}  🎭 TikTok İndirici
{Fore.YELLOW}[7]{Fore.RESET}  📘 Facebook İndirici
{Fore.YELLOW}[8]{Fore.RESET}  🐦 Twitter İndirici
{Fore.YELLOW}[9]{Fore.RESET}  📁 Dosya Gezgini
{Fore.YELLOW}[10]{Fore.RESET} 🎬 Video Dönüştür
{Fore.YELLOW}[11]{Fore.RESET} ✂️  Video Kes
{Fore.YELLOW}[12]{Fore.RESET} 🎵 Video'dan Ses Çıkar
{Fore.YELLOW}[13]{Fore.RESET} 🔍 URL Analizi
{Fore.YELLOW}[14]{Fore.RESET} 📊 İndirme Geçmişi
{Fore.YELLOW}[15]{Fore.RESET} ⚙️  Ayarlar
{Fore.YELLOW}[16]{Fore.RESET} 🍪 Cookie Yönetimi
{Fore.YELLOW}[17]{Fore.RESET} ℹ️  Hakkında

{Fore.RED}[0]{Fore.RESET}  ❌ Çıkış
""")
    
    def download_video_universal(self, url, quality="best"):
        """Evrensel video indirici - Tüm bypass yöntemleri dahil"""
        
        print(f"\n{Fore.YELLOW}[*] Video analiz ediliyor...{Fore.RESET}")
        
        # İlk deneme - Normal yöntem
        ydl_opts = {
            'format': 'best[height<=720]/best' if quality != "best" else 'best',
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        # Video bilgisini kontrol et
        age_restricted = False
        video_title = "Video"
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                video_title = info.get('title', 'Video')
                
                print(f"\n{Fore.CYAN}╔══════════════════════════════════════╗")
                print(f"║         VIDEO BİLGİLERİ              ║")
                print(f"╚══════════════════════════════════════╝{Fore.RESET}")
                print(f"{Fore.YELLOW}Başlık:{Fore.RESET} {video_title}")
                print(f"{Fore.YELLOW}Süre:{Fore.RESET} {self.format_duration(info.get('duration', 0))}")
                
        except Exception as e:
            if "Sign in to confirm" in str(e) or "age" in str(e).lower():
                age_restricted = True
                print(f"\n{Fore.RED}⚠️  YAŞ KISITLAMASI TESPİT EDİLDİ!{Fore.RESET}")
            else:
                print(f"{Fore.YELLOW}[!] Video bilgisi alınamadı, yine de denenecek...{Fore.RESET}")
        
        # Yaş kısıtlaması varsa kullanıcıya sor
        if age_restricted:
            print(f"\n{Fore.YELLOW}Bu video +18 yaş sınırlaması içeriyor.")
            print(f"Özel bypass yöntemi kullanılacak.{Fore.RESET}")
            
            choice = input(f"\n{Fore.GREEN}Devam edilsin mi? (E/h): {Fore.RESET}").lower()
            if choice != 'e':
                print(f"{Fore.YELLOW}İptal edildi.{Fore.RESET}")
                return False
        
        # İndirme denemeleri
        methods = [
            ("Normal", self.try_normal_download),
            ("Android Client", self.try_android_download),
            ("iOS Client", self.try_ios_download),
            ("Web Embedded", self.try_embedded_download),
            ("TV Client", self.try_tv_download),
            ("Cookie", self.try_cookie_download),
        ]
        
        for method_name, method_func in methods:
            print(f"\n{Fore.YELLOW}[*] {method_name} yöntemi deneniyor...{Fore.RESET}")
            
            if method_func(url, quality):
                print(f"\n{Fore.GREEN}[✓] Başarılı! Video indirildi: {video_title}{Fore.RESET}")
                self.save_to_history(url, video_title, f"video-{method_name.lower()}")
                return True
            
            print(f"{Fore.RED}[!] {method_name} başarısız{Fore.RESET}")
        
        # Son çare - youtube-dl
        print(f"\n{Fore.YELLOW}[*] youtube-dl deneniyor...{Fore.RESET}")
        if self.try_youtube_dl(url):
            print(f"\n{Fore.GREEN}[✓] youtube-dl ile indirildi!{Fore.RESET}")
            return True
        
        print(f"\n{Fore.RED}[!] Video indirilemedi. Çözüm önerileri:")
        print(f"1. Cookie dosyası kullanın")
        print(f"2. VPN kullanın")
        print(f"3. URL'yi kontrol edin{Fore.RESET}")
        
        return False
    
    def try_normal_download(self, url, quality):
        """Normal indirme"""
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': True,
                'progress_hooks': [self.download_progress],
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                return True
        except:
            return False
    
    def try_android_download(self, url, quality):
        """Android client ile indirme"""
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': True,
                'progress_hooks': [self.download_progress],
                'http_headers': {
                    'User-Agent': 'com.google.android.youtube/19.09.37 (Linux; U; Android 11)',
                },
                'extractor_args': {'youtube': {
                    'player_client': ['android'],
                    'skip': ['dash', 'hls']
                }}
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                return True
        except:
            return False
    
    def try_ios_download(self, url, quality):
        """iOS client ile indirme"""
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': True,
                'progress_hooks': [self.download_progress],
                'http_headers': {
                    'User-Agent': 'com.google.ios.youtube/19.09.3 (iPhone14,3; U; CPU iOS 15_6 like Mac OS X)',
                },
                'extractor_args': {'youtube': {
                    'player_client': ['ios'],
                    'skip': ['dash', 'hls']
                }}
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                return True
        except:
            return False
    
    def try_embedded_download(self, url, quality):
        """Web embedded client ile indirme"""
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': True,
                'progress_hooks': [self.download_progress],
                'extractor_args': {'youtube': {
                    'player_client': ['web_embedded'],
                }}
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                return True
        except:
            return False
    
    def try_tv_download(self, url, quality):
        """TV client ile indirme"""
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': True,
                'progress_hooks': [self.download_progress],
                'extractor_args': {'youtube': {
                    'player_client': ['tv_embedded'],
                }}
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                return True
        except:
            return False
    
    def try_cookie_download(self, url, quality):
        """Cookie ile indirme"""
        if not os.path.exists(self.cookie_file):
            return False
        
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': True,
                'progress_hooks': [self.download_progress],
                'cookiefile': self.cookie_file,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                return True
        except:
            return False
    
    def try_youtube_dl(self, url):
        """youtube-dl ile indirme"""
        try:
            cmd = f'youtube-dl -o "{self.download_path}/%(title)s.%(ext)s" "{url}"'
            result = subprocess.run(cmd, shell=True, capture_output=True)
            return result.returncode == 0
        except:
            return False
    
    def download_audio(self, url):
        """MP3 indirme"""
        print(f"\n{Fore.YELLOW}[*] Ses indiriliyor...{Fore.RESET}")
        
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': False,
                'progress_hooks': [self.download_progress],
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }] if self.check_ffmpeg() else [],
                'extractor_args': {'youtube': {
                    'player_client': ['android', 'web'],
                }}
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get('title', 'Audio')
                print(f"\n{Fore.GREEN}[✓] MP3 indirildi: {title}{Fore.RESET}")
                self.save_to_history(url, title, "audio")
                return True
                
        except Exception as e:
            print(f"{Fore.RED}[!] Hata: {str(e)}{Fore.RESET}")
            return False
    
    def download_playlist(self, url):
        """Playlist indirme"""
        print(f"\n{Fore.YELLOW}[*] Playlist analiz ediliyor...{Fore.RESET}")
        
        try:
            ydl_opts = {
                'format': 'best',
                'outtmpl': os.path.join(self.download_path, 'Playlists/%(playlist)s/%(playlist_index)s - %(title)s.%(ext)s'),
                'quiet': False,
                'ignoreerrors': True,
                'progress_hooks': [self.download_progress],
                'extractor_args': {'youtube': {
                    'player_client': ['android', 'web'],
                }}
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if 'entries' in info:
                    count = len(info['entries'])
                    title = info.get('title', 'Playlist')
                    
                    print(f"\n{Fore.CYAN}Playlist: {title}")
                    print(f"Video sayısı: {count}{Fore.RESET}")
                    
                    confirm = input(f"\n{Fore.GREEN}İndir? (E/h): {Fore.RESET}").lower()
                    if confirm == 'e':
                        ydl.download([url])
                        print(f"\n{Fore.GREEN}[✓] Playlist indirildi!{Fore.RESET}")
                        self.save_to_history(url, title, "playlist")
                        return True
                        
        except Exception as e:
            print(f"{Fore.RED}[!] Hata: {str(e)}{Fore.RESET}")
        
        return False
    
    def batch_download(self):
        """Toplu indirme"""
        print(f"\n{Fore.CYAN}=== TOPLU İNDİRME ==={Fore.RESET}")
        print(f"{Fore.YELLOW}URL'leri girin (boş satır = bitir):{Fore.RESET}")
        
        urls = []
        while True:
            url = input(f"URL {len(urls)+1}: ")
            if not url:
                break
            urls.append(url)
        
        if not urls:
            return
        
        success = 0
        for i, url in enumerate(urls, 1):
            print(f"\n{Fore.CYAN}[{i}/{len(urls)}]{Fore.RESET}")
            if self.download_video_universal(url):
                success += 1
        
        print(f"\n{Fore.GREEN}Tamamlandı! {success}/{len(urls)} başarılı{Fore.RESET}")
    
    def instagram_downloader(self):
        """Instagram indirici"""
        print(f"\n{Fore.CYAN}=== INSTAGRAM İNDİRİCİ ==={Fore.RESET}")
        url = input(f"{Fore.GREEN}Instagram URL: {Fore.RESET}")
        
        if url:
            # yt-dlp Instagram desteği var
            self.download_video_universal(url)
    
    def tiktok_downloader(self):
        """TikTok indirici"""
        print(f"\n{Fore.CYAN}=== TIKTOK İNDİRİCİ ==={Fore.RESET}")
        url = input(f"{Fore.GREEN}TikTok URL: {Fore.RESET}")
        
        if url:
            self.download_video_universal(url)
    
    def facebook_downloader(self):
        """Facebook indirici"""
        print(f"\n{Fore.CYAN}=== FACEBOOK İNDİRİCİ ==={Fore.RESET}")
        url = input(f"{Fore.GREEN}Facebook Video URL: {Fore.RESET}")
        
        if url:
            self.download_video_universal(url)
    
    def twitter_downloader(self):
        """Twitter indirici"""
        print(f"\n{Fore.CYAN}=== TWITTER İNDİRİCİ ==={Fore.RESET}")
        url = input(f"{Fore.GREEN}Tweet URL: {Fore.RESET}")
        
        if url:
            self.download_video_universal(url)
    
    def file_browser_menu(self):
        """Dosya gezgini"""
        selected = self.file_explorer.show_file_browser("DOSYA GEZGİNİ")
        if selected:
            print(f"\n{Fore.GREEN}Seçilen: {selected}{Fore.RESET}")
            input("Enter...")
    
    def video_converter(self):
        """Video dönüştürücü"""
        if not self.check_ffmpeg():
            print(f"{Fore.RED}[!] FFmpeg kurulu değil!")
            print(f"Kurulum: pkg install ffmpeg{Fore.RESET}")
            return
        
        selected = self.file_explorer.show_file_browser("DÖNÜŞTÜRÜLECEK VİDEO", filter_type='video')
        if not selected:
            return
        
        print(f"\n{Fore.CYAN}Format seçin:")
        print("[1] MP4")
        print("[2] AVI")
        print("[3] MKV")
        print("[4] MP3 (ses)")
        
        choice = input("Seçim: ")
        
        formats = {"1": "mp4", "2": "avi", "3": "mkv", "4": "mp3"}
        
        if choice in formats:
            output_format = formats[choice]
            output_file = selected.rsplit('.', 1)[0] + f".{output_format}"
            
            print(f"\n{Fore.YELLOW}[*] Dönüştürülüyor...{Fore.RESET}")
            
            if choice == "4":
                cmd = f'ffmpeg -i "{selected}" -vn -acodec libmp3lame "{output_file}"'
            else:
                cmd = f'ffmpeg -i "{selected}" "{output_file}"'
            
            try:
                subprocess.run(cmd, shell=True, check=True)
                print(f"{Fore.GREEN}[✓] Tamamlandı: {output_file}{Fore.RESET}")
            except:
                print(f"{Fore.RED}[!] Hata oluştu{Fore.RESET}")
    
    def video_cutter(self):
        """Video kesici"""
        if not self.check_ffmpeg():
            print(f"{Fore.RED}[!] FFmpeg kurulu değil!{Fore.RESET}")
            return
        
        selected = self.file_explorer.show_file_browser("KESİLECEK VİDEO", filter_type='video')
        if not selected:
            return
        
        print(f"\n{Fore.CYAN}Zaman formatı: SS veya MM:SS")
        start = input("Başlangıç: ")
        end = input("Bitiş: ")
        
        output = selected.rsplit('.', 1)[0] + "_cut.mp4"
        
        cmd = f'ffmpeg -i "{selected}" -ss {start} -to {end} -c copy "{output}"'
        
        try:
            subprocess.run(cmd, shell=True, check=True)
            print(f"{Fore.GREEN}[✓] Kesildi: {output}{Fore.RESET}")
        except:
            print(f"{Fore.RED}[!] Hata{Fore.RESET}")
    
    def extract_audio(self):
        """Video'dan ses çıkarma"""
        if not self.check_ffmpeg():
            print(f"{Fore.RED}[!] FFmpeg kurulu değil!{Fore.RESET}")
            return
        
        selected = self.file_explorer.show_file_browser("VİDEO SEÇ", filter_type='video')
        if not selected:
            return
        
        output = selected.rsplit('.', 1)[0] + ".mp3"
        
        cmd = f'ffmpeg -i "{selected}" -vn -acodec libmp3lame -q:a 2 "{output}"'
        
        try:
            print(f"\n{Fore.YELLOW}[*] Ses çıkarılıyor...{Fore.RESET}")
            subprocess.run(cmd, shell=True, check=True)
            print(f"{Fore.GREEN}[✓] Tamamlandı: {output}{Fore.RESET}")
        except:
            print(f"{Fore.RED}[!] Hata{Fore.RESET}")
    
    def url_analyzer(self):
        """URL analizi"""
        print(f"\n{Fore.CYAN}=== URL ANALİZİ ==={Fore.RESET}")
        url = input(f"{Fore.GREEN}URL: {Fore.RESET}")
        
        if not url:
            return
        
        try:
            ydl_opts = {'quiet': True, 'no_warnings': True}
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                print(f"\n{Fore.YELLOW}Başlık:{Fore.RESET} {info.get('title', 'N/A')}")
                print(f"{Fore.YELLOW}Süre:{Fore.RESET} {self.format_duration(info.get('duration', 0))}")
                print(f"{Fore.YELLOW}Yükleyen:{Fore.RESET} {info.get('uploader', 'N/A')}")
                
                views = info.get('view_count', 0)
                if views:
                    print(f"{Fore.YELLOW}İzlenme:{Fore.RESET} {views:,}")
                
                if info.get('age_limit', 0) >= 18:
                    print(f"{Fore.RED}Yaş Sınırı: +18{Fore.RESET}")
                
                # Formatlar
                if 'formats' in info:
                    print(f"\n{Fore.CYAN}Mevcut formatlar:{Fore.RESET}")
                    formats = info['formats']
                    
                    # Video formatları
                    videos = [f for f in formats if f.get('vcodec') != 'none']
                    if videos:
                        for f in sorted(videos, key=lambda x: x.get('height', 0), reverse=True)[:3]:
                            height = f.get('height', 'N/A')
                            size = f.get('filesize', 0)
                            if size:
                                size_mb = size / (1024*1024)
                                print(f"  • {height}p - {size_mb:.1f} MB")
                            else:
                                print(f"  • {height}p")
                
        except Exception as e:
            print(f"{Fore.RED}[!] Analiz hatası: {str(e)}{Fore.RESET}")
    
    def show_history(self):
        """İndirme geçmişi"""
        if not os.path.exists(self.history_file):
            print(f"{Fore.YELLOW}Geçmiş boş{Fore.RESET}")
            return
        
        try:
            with open(self.history_file, 'r') as f:
                history = json.load(f)
            
            if history:
                print(f"\n{Fore.CYAN}=== SON İNDİRMELER ==={Fore.RESET}")
                for item in history[-10:]:
                    print(f"{item['date']} - {item['title'][:50]} ({item['type']})")
        except:
            print(f"{Fore.RED}Geçmiş okunamadı{Fore.RESET}")
    
    def settings_menu(self):
        """Ayarlar"""
        print(f"\n{Fore.CYAN}=== AYARLAR ==={Fore.RESET}")
        print(f"[1] İndirme klasörü: {self.download_path}")
        print(f"[2] Geçmişi temizle")
        print(f"[3] Cache temizle")
        
        choice = input("\nSeçim: ")
        
        if choice == "1":
            new_path = self.file_explorer.show_file_browser("YENİ KLASÖR SEÇ", select_folder=True)
            if new_path:
                self.download_path = new_path
                print(f"{Fore.GREEN}[✓] Klasör değiştirildi{Fore.RESET}")
        
        elif choice == "2":
            if os.path.exists(self.history_file):
                os.remove(self.history_file)
                print(f"{Fore.GREEN}[✓] Geçmiş temizlendi{Fore.RESET}")
        
        elif choice == "3":
            cache_dir = os.path.expanduser("~/.cache/yt-dlp")
            if os.path.exists(cache_dir):
                shutil.rmtree(cache_dir)
                print(f"{Fore.GREEN}[✓] Cache temizlendi{Fore.RESET}")
    
    def cookie_manager(self):
        """Cookie yönetimi"""
        print(f"\n{Fore.CYAN}=== COOKIE YÖNETİMİ ==={Fore.RESET}")
        print("[1] Cookie yükle")
        print("[2] Cookie durumu")
        print("[3] Cookie sil")
        
        choice = input("\nSeçim: ")
        
        if choice == "1":
            print(f"\n{Fore.YELLOW}Cookie metni yapıştırın (boş satır = bitir):{Fore.RESET}")
            lines = []
            while True:
                line = input()
                if not line:
                    break
                lines.append(line)
            
            if lines:
                with open(self.cookie_file, 'w') as f:
                    f.write('\n'.join(lines))
                print(f"{Fore.GREEN}[✓] Cookie kaydedildi{Fore.RESET}")
        
        elif choice == "2":
            if os.path.exists(self.cookie_file):
                size = os.path.getsize(self.cookie_file)
                print(f"{Fore.GREEN}[✓] Cookie mevcut ({size} bytes){Fore.RESET}")
            else:
                print(f"{Fore.YELLOW}[!] Cookie yok{Fore.RESET}")
        
        elif choice == "3":
            if os.path.exists(self.cookie_file):
                os.remove(self.cookie_file)
                print(f"{Fore.GREEN}[✓] Cookie silindi{Fore.RESET}")
    
    def about(self):
        """Hakkında"""
        print(f"""
{Fore.CYAN}╔════════════════════════════════════════╗
║      TERMUX MEDIA DOWNLOADER v5.0      ║
╚════════════════════════════════════════╝{Fore.RESET}

{Fore.GREEN}Özellikler:{Fore.RESET}
• Yaş kısıtlaması otomatik bypass
• 6 farklı bypass yöntemi
• 1000+ site desteği
• Dahili dosya gezgini
• Video dönüştürme ve kesme

{Fore.YELLOW}Desteklenen siteler:{Fore.RESET}
YouTube, Instagram, TikTok, Facebook,
Twitter, Vimeo, Dailymotion ve daha fazlası

{Fore.CYAN}Bypass yöntemleri:{Fore.RESET}
Android, iOS, Web Embedded, TV Client,
Cookie, youtube-dl fallback
""")
    
    # Yardımcı metodlar
    def check_ffmpeg(self):
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True)
            return True
        except:
            return False
    
    def format_duration(self, seconds):
        if not seconds:
            return "N/A"
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        if h > 0:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"
    
    def download_progress(self, d):
        if d['status'] == 'downloading':
            try:
                percent = d.get('_percent_str', 'N/A')
                speed = d.get('_speed_str', 'N/A') 
                print(f"\r{Fore.YELLOW}İndiriliyor: {percent} - Hız: {speed}{Fore.RESET}", end='')
            except:
                pass
        elif d['status'] == 'finished':
            print(f"\n{Fore.GREEN}[✓] Tamamlandı{Fore.RESET}")
    
    def save_to_history(self, url, title, media_type):
        try:
            history = []
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    history = json.load(f)
            
            history.append({
                'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
                'url': url,
                'title': title[:100],
                'type': media_type
            })
            
            with open(self.history_file, 'w') as f:
                json.dump(history[-100:], f)
        except:
            pass
    
    def run(self):
        """Ana döngü"""
        while True:
            try:
                self.show_banner()
                self.show_menu()
                
                choice = input(f"\n{Fore.GREEN}Seçim: {Fore.RESET}")
                
                if choice == "0":
                    print(f"\n{Fore.YELLOW}Güle güle! 👋{Fore.RESET}")
                    break
                
                elif choice == "1":
                    url = input(f"{Fore.GREEN}Video URL: {Fore.RESET}")
                    if url:
                        quality = input(f"{Fore.GREEN}Kalite (best/720/480): {Fore.RESET}") or "best"
                        self.download_video_universal(url, quality)
                
                elif choice == "2":
                    url = input(f"{Fore.GREEN}Video/Müzik URL: {Fore.RESET}")
                    if url:
                        self.download_audio(url)
                
                elif choice == "3":
                    url = input(f"{Fore.GREEN}Playlist URL: {Fore.RESET}")
                    if url:
                        self.download_playlist(url)
                
                elif choice == "4":
                    self.batch_download()
                
                elif choice == "5":
                    self.instagram_downloader()
                
                elif choice == "6":
                    self.tiktok_downloader()
                
                elif choice == "7":
                    self.facebook_downloader()
                
                elif choice == "8":
                    self.twitter_downloader()
                
                elif choice == "9":
                    self.file_browser_menu()
                
                elif choice == "10":
                    self.video_converter()
                
                elif choice == "11":
                    self.video_cutter()
                
                elif choice == "12":
                    self.extract_audio()
                
                elif choice == "13":
                    self.url_analyzer()
                
                elif choice == "14":
                    self.show_history()
                
                elif choice == "15":
                    self.settings_menu()
                
                elif choice == "16":
                    self.cookie_manager()
                
                elif choice == "17":
                    self.about()
                
                else:
                    print(f"{Fore.RED}[!] Geçersiz seçim{Fore.RESET}")
                
                if choice != "0":
                    input(f"\n{Fore.YELLOW}Devam için Enter...{Fore.RESET}")
                    
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}İptal edildi{Fore.RESET}")
                break
            except Exception as e:
                print(f"{Fore.RED}[!] Hata: {e}{Fore.RESET}")
                input("Enter...")

def main():
    # yt-dlp güncelle
    print(f"{Fore.YELLOW}[*] Güncelleme kontrolü...{Fore.RESET}")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp"], 
                   capture_output=True)
    
    app = TermuxMediaDownloader()
    app.run()

if __name__ == "__main__":
    main()
