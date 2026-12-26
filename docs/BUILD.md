# 재빌드

준비물: Python 3(numpy, Pillow, av, scipy, capstone, keystone-engine, imageio-ffmpeg), 원본 ISO, 서울한강체·나눔스퀘어네오 글꼴, xdelta3. 작업 폴더의 상위 폴더에 원본 ISO와 글꼴을 둔다.

```powershell
python tools/movko.py build OP             # 오프닝 자막 (엔딩은 ED)
python tools/build.py                      # 글꼴·그림·글·실행 파일을 만들고 (Korean).iso 생성
python tools/widescreen.py                 # PCSX2 와이드 패치 생성
xdelta3 -e -0 -S none -f -s 'Taikou Risshiden V (Japan) (Koei the Best).iso' 'Taikou Risshiden V (Korean) (Koei the Best).iso' Taikou_Risshiden_5_PS2_KO_v1.0.xdelta
```

공개본은 도구 안의 일본어 낱말을 `〈원문〉`으로 가리고, 번역(`translation/`)도 원문 없이 번호와 한국어만 남겼다. 그래서 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.
