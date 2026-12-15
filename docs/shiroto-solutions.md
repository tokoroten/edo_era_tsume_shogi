# 素人詰将棋: 詰みを證明した圖（2026-11-29・DF-PN）

`docs/shiroto-dfpn.txt` から生成。手數は**證明深さ**（plies）で、全應手を覆う最小値。
初手一意は `docs/shiroto-unique-dfpn.txt`（unique / multiple）。
手順は DF-PN が返した主變化で、打ち歩詰めを含まない。

| 圖 | 頁 | 手數 | 初手一意 | 手順 |
|---|---|---|---|---|
| 1 | R0000007右 | 1 | 複 | R*6a |
| 2 | R0000007左 | 3 | 複 | 5b4a+ 5a4a G*4b |
| 3 | R0000008右 | 3 | ○ | 2d1c+ 3a3b 5a4b+ |
| 4 | R0000008左 | 9 | ○ | S*3b 3a2b 2d2c+ 2b1a 3b2a+ 1a2a 4c3b+ 2a1a 2c2b |
| 6 | R0000009左 | 1 | 複 | 7c8b+ |
| 7 | R0000010右 | 3 | ○ | 2c1b+ 1c1b 3d2c |
| 8 | R0000010左 | 7 | ○ | R*5a 5b5a L*5c 6a5c B*7c R*6b 7c6b+ |
| 9 | R0000011右 | 3 | 複 | R*4c 4a3a R*4a |
| 10 | R0000011左 | 3 | ○ | 2f3g 2g2h 3g2h |
| 11 | R0000012右 | 3 | ○ | R*6a 7a8b 6a6b+ |
| 12 | R0000012左 | 5 | ○ | 1b2b 3a2b 1c2c+ 2b1a S*1b |
| 13 | R0000013右 | 7 | 複 | B*3c 2a2b N*2c 1a2a 4b3a+ 2b3a 3c1a+ |
| 14 | R0000013左 | 3 | ○ | 6b7c+ 9a8a 6c7b |
| 15 | R0000014右 | 3 | ○ | B*3c 2a3c S*2b |
| 16 | R0000014左 | 3 | ○ | 4b4a 6a6b 7e6c+ |
| 17 | R0000015右 | 5 | ○ | 3b2c+ 3c2c 5b4a+ S*3b 4a3b |
| 18 | R0000015左 | 1 | 複 | S*8d |
| 19 | R0000016右 | 1 | 複 | R*9h |
| 20 | R0000016左 | 7 | ○ | 3c4c+ 4e3e B*1c 3e2e 4c2c 2e1e L*1f |
| 21 | R0000017右 | 1 | 複 | 5c8f+ |
| 22 | R0000017左 | 7 | ○ | 1c2b 3c2b 3d4b+ 3a2a 4b3b 2a1a N*2c |
| 23 | R0000018右 | 3 | ○ | 4i1f 6a5a 1f5b+ |
| 24 | R0000018左 | 1 | ○ | 2a1a+ |
| 25 | R0000019右 | 29 | ○ | S*8f 9g9f P*9g 9h9g 8f8e 9f9e P*9f 9g9f 8e8d 9e9d P*9e 9f9e 8d8c 9d9c P*9d 9e9d 8c8b 9c9b P*9c 9d9c 8b8a 9b9a P*9b 9c9b 8a9b 9a9b G*8c 9b8a 8c8b |
| 26 | R0000019左 | 1 | 複 | R*7a |
| 27 | R0000020右 | 1 | 複 | N*7c |
| 28 | R0000020左 | 3 | 複 | 2b2a 1b1a 3c2b |
| 29 | R0000021右 | 5 | ○ | 7b8c 8d8c B*9b 8c7b G*6b |
| 30 | R0000021左 | 1 | 複 | 7c8b+ |
| 31 | R0000022右 | 9 | ○ | S*3b 3a3b N*2d 2c2d B*4a 3b2b G*2c 2b3a 4a3b+ |
| 32 | R0000022左 | 1 | ○ | R*9c |
| 33 | R0000023右 | 1 | 複 | B*8d |
| 34 | R0000023左 | 3 | ○ | 5d9d 9h8i 9d9i |
| 35 | R0000024右 | 1 | 複 | 5b3b |
| 36 | R0000024左 | 27 | ○ | 9i9c+ 8a9c P*9b 9a8a P*8b 8a7a P*7b 7a6a P*6b 6a5a P*5b 5a4a P*4b 4a3a P*3b 3a2a P*2b 2a1a 1i1d 2e1d 2b2a+ 1a2a 3b3a+ 2a3a B*1c 3a2a 1c2b+ |
| 37 | R0000025右 | 7 | ○ | 9a8b+ 8a8b 8d9c 8b8a 8e7c 7b7c 5c7a+ |
| 38 | R0000025左 | 1 | 複 | R*1f |
| 39 | R0000026右 | 1 | 複 | R*1b |
| 40 | R0000026左 | 5 | ○ | L*2e 6e2e G*1c 2c2d G*2c |
| 41 | R0000027右 | 19 | ○ | 6i1i 8i1i 3a2a 1a2a L*2c 2a3a 2c2b+ 3a4a 2b3b 4a5a 3b4b 5a6a 4b5b 6a7a 5b6b 7a8a 6b7b 8a9b 7b8b |
| 43 | R0000028右 | 7 | ○ | P*8b 8a8b 5c7a 8b9a P*9b 9a8a 6d7b+ |
| 44 | R0000028左 | 19 | ○ | 1c2b 1a2b N*1d 2d1d 5c5b+ N*4b 5b4b 2b1a P*1b 1d1b 4b1b 1a1b P*1c 2a1c 2e1c+ 1b1a R*1b 1a2a 1b2b+ |
| 45 | R0000029右 | 11 | 複 | 9d8b+ 8c8b P*9b 8b9b 8d9b+ 9a9b R*8b 9b9c 8b8d+ 9c9b 8d8b |
| 46 | R0000029左 | 7 | ○ | 7c7b+ 8b9a 7b6a 9a8b 6d7b+ 8b9b 6a8a |
| 47 | R0000030右 | 21 | 複 | 9a9b+ 1b2c 9b2b 2c3d 2b3c 3d4e 3c4d 4e5f 4d5e 5f6g 5e6f 6g7h 5i6i 7h8i 6i7i 8i7i B*8h 7i8i 6f6i G*7i 6i7i |
| 48 | R0000030左 | 21 | 複 | L*5i 5a6a 1b5b 6a7a L*7c 7a8a 7c7b+ 8a9b 7b7c 9b9c 5b8b 9c9d 8b8c 9d9e 9g9f 9e9f 8c8g 9f9e P*9f 9e9d 8g8c |
| 49 | R0000031右 | 1 | 複 | L*1c |
| 50 | R0000031左 | 11 | ○ | 9h9i 7i8h 7f9h 8h7h 9h8i 7h8g 9i9g 8g9g 9c7e+ 9g8g 7e8f |
| 51 | R0000032右 | 7 | ○ | 2c3b+ 2a3c 1b2c+ 3a2c S*2b 1c1b 3b2a |
| 52 | R0000032左 | 17 | ○ | 8f4b+ 5a6b 9g5c+ 6b7c 5c6d 7c8d 6d7e 8d7c 4b6d 7c6b N*7d 6b7a 7e9c 7b8b 6d8b 9a8b 9c8b |
| 53 | R0000033右 | 13 | ○ | 5e4c 4a4c P*5b 5a4a 2b3a+ 2a3a P*4b 3a4b 5d4b+ 4c4b G*3a 4a3a 2d3b+ |
| 54 | R0000033左 | 3 | 複 | R*4a 2b3a G*1b |
| 55 | R0000034右 | 5 | 複 | B*6d 5b5c 6d5c+ 3a2b N*3d |
| 56 | R0000034左 | 3 | 複 | R*1d 2b1c R*2b |
| 57 | R0000035右 | 7 | ○ | 6b5b+ 5a5b 6c6a+ R*5a 4d5b+ 4a3a 6a5a |
| 58 | R0000035左 | 19 | ○ | 6e4e 4d5c 4e4c 5c6d 8c6e+ 6g6e 4c6c 6d5e 6c6e 5e4d 6e4e 4d5c R*4c 5c5b 4c4a+ 5b5c 4a4c 5c6d 4c6c |
| 59 | R0000036右 | 3 | ○ | 3e2c 1a1b N*2d |
| 60 | R0000036左 | 11 | ○ | 4h5h 5i4i 5h4h 4i3i 4h3h 3i4i 6h4h 4i5i 3h3i S*4i 3i4i |
| 61 | R0000037右 | 3 | ○ | 8c9b 8a9c 6c9c+ |
| 62 | R0000037左 | 9 | 複 | 7e7b+ 6c6d 7a8b+ 6d5c 4e5d 5c5d 6f5e 5d5c 8b6d |
| 63 | R0000038右 | 11 | ○ | 9c8b+ 9b8b S*8c 8b8a 6a7b+ 8a9a 7b8b 7a8b P*9b 9a8a 6d7b+ |
| 64 | R0000038左 | 3 | ○ | B*4d 2b1c B*2b |
| 65 | R0000039右 | 21 | ○ | 3e1e 1f1e 5c1c+ 1b1c 4d3c+ 3b3c 6b2f+ 1e1d 2f2e 1d2c 2e2d 2c1b 2d1c 1b1c L*1e R*1d 1a2b 1c1b 1e1d R*1c R*1a |
| 66 | R0000039左 | 11 | ○ | 6d8f 8e8f P*9f 8f9f 7f9f 9e9f 7h8g 9f8e R*8f 8e7e 8g7f |
| 68 | R0000040左 | 7 | ○ | S*6e 6d6e G*6d 5c6d 7b5b+ G*5c 3b4c+ |
| 69 | R0000041右 | 9 | ○ | 3e2e 1e2e G*3e 2e1e 1c1d 1e1d G*2d 1d1e 2d2e |
| 70 | R0000041左 | 5 | ○ | 5c4d+ 5e4d 3c6c 5d5e 6c6d |
| 71 | R0000042右 | 7 | ○ | 7e6d 5e6d 9c6c+ 6d5e 4c5d 4e5d 6c5d |
| 72 | R0000042左 | 9 | ○ | 4c3a+ 2b3a 5c3c 3b4a 3c3a 4a5b R*5c 5b6b 3a7a |
| 73 | R0000043右 | 3 | 複 | 7a6a 5b6a N*4c |
| 74 | R0000043左 | 9 | ○ | 2g1h 2i1h 5g1g 1h2i 1g1i 2i3h 2c2g+ 3h4h 2g3g |
| 75 | R0000044右 | 7 | ○ | 4b3c+ 3b2b 1c2a+ 1a2a 2d3b+ 2b3b 3c1a |
| 76 | R0000044左 | 7 | 複 | 3i4h 4f4h+ B*4i 4h4i 6c6g+ 5e6g 3h4g |
| 77 | R0000045右 | 15 | 複 | S*7b 6c7b 4a5a 6a5a 4b4a+ 5a6a 4a5a 6a5a 4d4a+ 5a6a 4a5a 6a5a 5e3c+ G*4b S*5b |
| 78 | R0000045左 | 3 | ○ | 3c4c+ 6d4b 4c4b |
| 79 | R0000046右 | 19 | ○ | R*3i 3h3i R*1i 2i3h 1i3i 3h2g S*3f 2g1f G*2f 1f2f 8d6b+ 2f1f 6b5b R*4c 5b4c G*3d 4c3d 1f2f R*1f |
| 80 | R0000046左 | 1 | ○ | 8g9f |
| 81 | R0000047右 | 15 | ○ | N*8e 8d8e 8c9d 9c8b 9d8c+ 8e8c 9b8c+ 8b8c 4c6a S*7b P*8d 8c7c R*8c 7b8c 6a8c+ |
| 82 | R0000047左 | 15 | ○ | 7f5d 6d5d 9f6c+ 8a9a 8i9i B*9c 9i9c 8d9c B*7c R*8b 8c8b 9c8b R*8a 9a9b 8a8b+ |
| 83 | R0000048右 | 13 | ○ | 6d6c+ 5c6c 6g4e 6c7d B*4g 7d8d 6a8a+ P*8b 8a8b 8d9d 4e7b+ 9d9e 7g8f |
| 84 | R0000048左 | 33 | ○ | 9h6h 6i7i 6h7h 7i6i 1h6h 6i5i 5g5h 5i4i 7h7i 4i3h 5h4h 3h2g 7i2i 2g1g 1i2h 1g2f 2h3g 2f1e 3g2f 1e1d 2i1i P*1h 1i1h 1d2c 6h6c+ 5b6c B*1b 2c2b P*2c 2b1a 1b2a+ 1a2a N*3c |
| 85 | R0000049右 | 15 | ○ | 9i9a+ 1a2b 9a2a 2b3c 8g3b+ 3c4d 3b5d 4d3d 2a3b 3d2e 5d3f 2e1e 3b3e 2d2e 3e2e |
| 86 | R0000049左 | 3 | ○ | 9e7g 2b9b 9a9b+ |
| 87 | R0000050右 | 25 | ○ | 9h8g 9f8g 7d7g 8g9h 7g9g 9h8i 6i7i 8i7i 9g9i 7i6h 9i6i 6h7g 6i6g 7g8f N*7h 8f7e 6g6f 7e7d S*7e 7d7c 6f6d 7c8b 9d8c 8b9c 6d8d |
| 89 | R0000051右 | 3 | ○ | 6f5f 5c5f 9c4h+ |
| 90 | R0000051左 | 25 | ○ | 4g2e 2b2e 3e6e 5f6e N*5c 6a5a 3g1e R*4b 5c4a+ 5a6a 4a5a 6a5a 4d5b+ 5a5b 1e4b+ 5b6c 7c6d+ 6e6d 4b6d 6c5b 4f4b+ 5b6a R*4a B*5a 4a5a+ |
| 92 | R0000052左 | 11 | ○ | R*7c 7g8h 9h8i 8h7i 7h2c+ 6h7g 7c7g+ 8f7h+ 2c7h 6f7h+ 7g7h |
