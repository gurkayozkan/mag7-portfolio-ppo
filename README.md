# Magnificent 7 Portfolio PPO

Financial Engineering Graduation Project. Bu sürüm, Magnificent 7 hisselerinden oluşan bir portföyü haftalık olarak yeniden ağırlıklandırmak için PPO kullanır.

[BASLANGIC.ipynb](BASLANGIC.ipynb) Python kodunu, Türkçe açıklamaları ve kayıtlı tablo ve grafikleri içerir. İlk okumada 10. bölüm portföy ortamını, 13. bölüm eğitimi, 16. bölüm validation sonuçlarını gösterir.

## Model 1

Her hisse için son 12 haftanın getirisi ve volatilitesi ile mevcut portföy ağırlıkları modele girer. Ödül haftalık net log getiridir. A maliyetsiz, B işlem maliyetiyle, C işlem maliyeti ve HOLD kuralıyla eğitilir. Üçü de 2020–2021 validation döneminde aynı 10 baz puan maliyetle karşılaştırılır. Eğitim dönemi 2015–2019, ayrılmış son test dönemi 2022–2025’tir.

## VS Code’da çalıştırma

1. Repoyu klonla ve klasörü VS Code’da aç. Python ve Jupyter eklentilerini kullan.
2. Notebook’ta seçeceğin Python ortamının terminalinde `python -m pip install -r requirements.txt` komutunu çalıştır. Kayıtlı deney Python 3.13.9 ile çalıştırıldı.
3. `BASLANGIC.ipynb` dosyasını aç, aynı Python ortamını kernel olarak seç ve kayıtlı karşılaştırmayı yeniden üretmek için **Run All** ile çalıştır. Notebook girdileri `data/` klasöründeki CSV’lerden okur. Varsayılan ayarda üç bölüm toplam 30 eğitim yapar. İlk incelemede `SEEDS = [0]` ile validation hücrelerini çalıştırabilirsin.

## Model 1 verisi

[`data/`](data/) klasörü AAPL, MSFT, AMZN, GOOGL, META, NVDA ve TSLA için kayıtlı deneyde kullanılan haftalık fiyat CSV’lerini içerir. Notebook dosyalardaki `timestamp` ve `adjusted close` sütunlarını okur ve 2014–2025 dönemini kullanır. CSV’lerin SHA-256 değerleri notebook’un kayıtlı deney bilgilerindedir. [Alpha Vantage haftalık düzeltilmiş veri formatı](https://www.alphavantage.co/documentation/#weeklyadj)

## Model 2

Notebook’un 19–23. bölümleri Model 1-B’yi iki modelle karşılaştırır. Birincisi üç makro göstergeyi, ikincisi ayrıca yedi şirketin ciro büyümesini kullanır. Validation 2020–2021, son test 2022–2025’tir. PPO ayarları ve işlem maliyeti ortaktır.

[`model2_weekly_inputs.csv`](data/model2_weekly_inputs.csv), haftalık kararlar için kullanılan değerleri, yayın ve dosyalama tarihleriyle birlikte içerir. Kaynakları yeniden indirip tabloyu üretmek için `python data/prepare_model2_data.py data/.model2-raw --download` komutu kullanılabilir. Sonuçların dayandığı tablo parmak izi notebook’ta gösterilir.

## Model 3 ve SHAP

24–27. bölümler, Model 2'ye faaliyet marjının yıllık değişimini ekler, 2020–2021 validation performansını karşılaştırır ve önerilen portföy ağırlıklarını SHAP ile açıklar.

[`model3_weekly_margin.csv`](data/model3_weekly_margin.csv) şirketlerin faaliyet kârı toplamlarını ve bilgi erişim tarihlerini içerir. SEC verisinden yeniden üretmek için `python data/prepare_model2_data.py data/.model3-raw --margin --download` komutunu kullan.

EPS revizyonu için 2014 sonundan başlayarak yedi hissenin tarihli yıllık tahmin arşivi gerekir. Böyle bir arşiv varsa, aynı hisse bölünmesi bazındaki konsensüsleri `ticker,as_of_date,fiscal_period_end,consensus_eps` sütunlarıyla dışa aktar. Yıl değişimlerinde aynı mali yıla ait iki tahmin bulunabilmesi için ileri mali yılları da dışa aktarıma dahil et. Haftalık girdiyi `python data/prepare_model2_data.py data/.model3-raw --eps-snapshots <dosya.csv>` komutuyla üret. Notebook bu girdi mevcut olduğunda EPS karşılaştırmasını ekler.

## İleri dönem testi

28–29. bölümlerde validation ortalama Sharpe’ı en yüksek PPO kurulumu, 2 Ocak–6 Kasım 2026 döneminde üç benchmark ile karşılaştırılır. Aynı beş seed’in ileri dönem ağırlık kararları SHAP ile açıklanır. Yayımlanma tarihleriyle eşleştirilmiş girdiler [`model3_forward_inputs.csv`](data/model3_forward_inputs.csv) dosyasındadır. Veriyi yeniden üretmek için `python data/prepare_model2_data.py data/.forward-raw --forward --download` komutunu kullan.
