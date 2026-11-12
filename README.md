# Magnificent 7 Portfolio PPO

Financial Engineering Graduation Project. Bu sürüm, Magnificent 7 hisselerinden oluşan bir portföyü haftalık olarak yeniden ağırlıklandırmak için PPO kullanır.

[BASLANGIC.ipynb](BASLANGIC.ipynb) Python kodunu, Türkçe açıklamaları ve kayıtlı tablo ve grafikleri içerir. İlk okumada 10. bölüm portföy ortamını, 13. bölüm eğitimi, 16. bölüm validation sonuçlarını gösterir.

## Model 1

Her hisse için son 12 haftanın getirisi ve volatilitesi ile mevcut portföy ağırlıkları modele girer. Ödül haftalık net log getiridir. A maliyetsiz, B işlem maliyetiyle, C işlem maliyeti ve HOLD kuralıyla eğitilir. Üçü de 2020–2021 validation döneminde aynı 10 baz puan maliyetle karşılaştırılır. Eğitim dönemi 2015–2019, ayrılmış son test dönemi 2022–2025’tir.

## VS Code’da çalıştırma

1. Repoyu klonla ve klasörü VS Code’da aç. Python ve Jupyter eklentilerini kullan.
2. Notebook’ta seçeceğin Python ortamının terminalinde `python -m pip install -r requirements.txt` komutunu çalıştır. Kayıtlı deney Python 3.13.9 ile çalıştırıldı.
3. `BASLANGIC.ipynb` dosyasını aç, aynı Python ortamını kernel olarak seç ve **Run All** ile çalıştır. Notebook, repoyla gelen CSV’leri `data/` klasöründen okur. Varsayılan ayar 15 eğitim yapar. İlk inceleme için ilk kod hücresinde `SEEDS = [0]` kullanabilirsin.

## Model 1 verisi

[`data/`](data/) klasörü AAPL, MSFT, AMZN, GOOGL, META, NVDA ve TSLA için kayıtlı deneyde kullanılan haftalık fiyat CSV’lerini içerir. Notebook dosyalardaki `timestamp` ve `adjusted close` sütunlarını okur ve 2014–2025 dönemini kullanır. CSV’lerin SHA-256 değerleri notebook’un kayıtlı deney bilgilerindedir. [Alpha Vantage haftalık düzeltilmiş veri formatı](https://www.alphavantage.co/documentation/#weeklyadj)

## Sıradaki deneyler

Önce makro ve temel analiz göstergelerini ekleyip yeni PPO modellerini Model 1 ile karşılaştıracağız. Ardından SHAP ile modelin önerdiği portföy ağırlıklarında hangi özelliklerin etkili olduğunu inceleyeceğiz.
