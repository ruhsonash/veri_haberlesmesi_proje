# IP Parçalama ve MTU Değerinin UDP Paket Teslim Başarısına Etkisi

**Ders:** Veri Haberleşmesi ve Bilgisayar Ağları
**Öğrenci:** Rukhshona Shamsuddinova, Bilgisayar Mühendisliği, İstanbul Esenyurt Üniversitesi
**Tarih:** 09.12.2026

## Araştırma sorusu

Paket kaybı olan bir ağda MTU değerinin küçülmesi, parçalanan UDP paketlerinin teslim başarısını nasıl etkiler?

Bir UDP paketi IP katmanında parçalanırsa, tek bir parçanın kaybı paketin tamamını kaybettirir. Parça sayısı n, parça kayıp olasılığı p ise beklenen teslim olasılığı **(1 − p)^n** olur. Deney bu modeli ölçümle karşılaştırır.

## Deney özeti

| Parametre | Değerler |
|---|---|
| MTU (bayt) | 1500, 1000, 576 |
| Paket kaybı (%) | 0, 1, 2, 5, 10 |
| UDP veri boyutu | 4000 bayt |
| Gönderilen paket sayısı | 1000 (her ölçümde) |
| Tekrar | 3 |
| Toplam ölçüm | 3 × 5 × 3 = 45 |

4000 baytlık UDP verisi (+8 bayt UDP başlığı) MTU 1500, 1000 ve 576'da sırasıyla **3, 5 ve 8 IP parçasına** bölünür.

## Klasör yapısı

```
ip_frag_proje/
├── code/
│   ├── receiver.py          UDP alıcı (gelen paketleri sayar)
│   ├── sender.py            UDP gönderici (N paket, SIZE bayt)
│   ├── run_experiment.sh    Tüm deneyi otomatik çalıştırır (45 ölçüm)
│   └── plot_results.py      Özet tablo ve grafik üretir
├── data/
│   ├── results.csv          Ham ölçümler (mtu, loss_pct, run, sent, received)
│   └── summary.csv          Ortalama ve standart sapma (üretilen)
├── pcap/
│   ├── mtu1500_udp_frag.pcap
│   └── mtu1500_udp_frag.pcapng   Wireshark kaydı (parçalanmış UDP paketleri)
├── graphs/
│   └── success_vs_loss.png  Ölçüm ve teori grafiği
├── screenshots/             Deney sırasında alınan ekran görüntüleri
├── paper/                   Bildiri (Word ve PDF)
└── README.md
```

## Gereksinimler

- Windows 10/11 + **WSL2** (Ubuntu)
- Ubuntu içinde: `python3`, `python3-pandas`, `python3-matplotlib`, `iproute2`, `tcpdump`, `iputils-ping`
- Windows'ta **Wireshark** (pcapng dosyalarını incelemek için)

## Kurulum

1. PowerShell'i **yönetici olarak** aç ve çalıştır:
   ```
   wsl --install -d Ubuntu
   ```
   Bilgisayarı yeniden başlat, Ubuntu'da kullanıcı adı ve şifre belirle.
2. Ubuntu'da gerekli paketleri kur:
   ```
   sudo apt update && sudo apt install -y python3 python3-matplotlib python3-pandas iproute2 tcpdump iputils-ping
   ```
3. Paket kaybı üretilebildiğini doğrula (`netem` çalışıyor mu):
   ```
   sudo tc qdisc add dev lo root netem loss 30%
   tc qdisc show dev lo
   sudo ping -c 100 -i 0.01 127.0.0.1 | tail -3
   sudo tc qdisc del dev lo root
   ```
   Yaklaşık %50 paket kaybı görülmelidir (gidiş ve dönüşte ayrı ayrı %30 kayıp).
4. Proje klasörünü `~/ip_frag_proje` altına kopyala.

## Deneyi çalıştırma

```
cd ~/ip_frag_proje
sudo bash code/run_experiment.sh
```

- Süre yaklaşık 4-5 dakikadır. Çalışırken başka iş yapma, ölçümü bozabilir.
- Script, her ölçümden önce kayıp ve MTU ayarını uygular, sonunda MTU'yu 65536'ya geri alır.
- Sonuçlar `data/results.csv` dosyasına yazılır. Eski sonuç varsa `data/results_backup_*.csv` olarak yedeklenir.
- Script, alıcıdaki parça birleştirme tamponunu geçici olarak büyütür (`net.ipv4.ipfrag_high_thresh`, `ipfrag_low_thresh`) ve zaman aşımını 1 sn yapar (`net.ipv4.ipfrag_time`). Deney bitince değerleri eski haline döndürmeyi dener. Hata mesajı çıkarsa elle düzelt:
  ```
  sudo sysctl -w net.ipv4.ipfrag_low_thresh=3145728
  sudo sysctl -w net.ipv4.ipfrag_high_thresh=4194304
  sudo sysctl -w net.ipv4.ipfrag_time=30
  ```

## Grafik ve özet tablo

```
python3 code/plot_results.py
```
`data/summary.csv` ve `graphs/success_vs_loss.png` üretilir.

## Parçalamayı gözlemleme

MTU'yu 1500 yap ve 4000 baytlık ping at (iki ayrı Ubuntu sekmesinde):

```
# 1. sekme
sudo ip link set dev lo mtu 1500
sudo tcpdump -i lo -n -v icmp

# 2. sekme
ping -c 1 -s 4000 127.0.0.1
```
Çıktıda `offset 0`, `offset 1480`, `offset 2960` ve `flags [+]` satırları görülmelidir.

Wireshark kaydı almak için:
```
sudo tcpdump -i lo -n -c 15 -w pcap/mtu1500_udp_frag.pcap ip proto 17 &
sleep 2; python3 code/sender.py 5 4000; sleep 1
```
Dosyayı Windows'ta Wireshark ile aç ve şu filtreyi kullan:
```
ip.flags.mf == 1 || ip.frag_offset > 0
```

İş bitince MTU'yu eski haline döndür:
```
sudo ip link set dev lo mtu 65536
```

## Beklenen sonuçlar (kendi ölçümlerimden)

Üç tekrarın ortalaması, teslim başarısı (%):

| MTU | %1 kayıp | %2 | %5 | %10 |
|---|---|---|---|---|
| 1500 (n=3) | 97,00 | 94,43 | 86,53 | 71,83 |
| 1000 (n=5) | 94,43 | 90,03 | 77,87 | 59,63 |
| 576 (n=8) | 91,07 | 85,47 | 66,57 | 42,93 |

Ölçümler (1 − p)^n modelinden en fazla yaklaşık 1,2 puan sapmıştır. Kayıpsız (%0) ölçümlerin tamamında 1000/1000 paket alınmıştır. Küçük sapmalar rastgele kayıptan kaynaklanır, birebir aynı sayıları görmek beklenmemelidir.

## Bilinen sınırlılıklar

- Deney tek bilgisayarın loopback arayüzünde yapılmıştır, gerçek bir ağdaki gecikme ve yönlendirici davranışı yoktur.
- Kayıp rastgele ve bağımsızdır, ardışık (burst) kayıp denenmemiştir.
- Yalnızca UDP ve tek paket boyutu kullanılmıştır, DF bayrağı ve PMTUD incelenmemiştir.
- Her koşul üç kez tekrarlanmıştır.
- Alıcı parça birleştirme tamponu varsayılan değerlerdeyken ilk denemede tutarsız sonuçlar alınmıştır, ayrıntı bildirinin Tartışma bölümündedir.

## Yapay zekâ kullanımı

Deneyler yazar tarafından kendi bilgisayarında kurulan ortamda çalıştırılmış, ölçümler yazar tarafından üretilmiştir. Kod ve metin taslağının hazırlanmasında yapay zekâ asistanından (Claude, Anthropic) yardım alınmıştır.
