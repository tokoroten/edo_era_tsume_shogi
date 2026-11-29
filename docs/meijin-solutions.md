# 名人詰将棋百番: 詰みを證明した圖（2026-11-29・DF-PN）

`docs/meijin-dfpn.txt` から生成。手數は**證明深さ**（plies）で、全應手を覆う最小値。
初手一意は `docs/meijin-unique-dfpn.txt`（unique / multiple）。
手順は DF-PN が返した主變化で、打ち歩詰めを含まない。

| 圖 | 頁 | 手數 | 初手一意 | 手順 |
|---|---|---|---|---|
| 1 | R0000005左 | 1 | 複 | G*6b |
| 2 | R0000006右 | 3 | 複 | 6b7c+ 8c9c L*9d |
| 3 | R0000006左 | 5 | 複 | 5f4e 8a9b G*8c 8b8c 7c8c |
| 4 | R0000007右 | 9 | ○ | 4c3b 3c3b 6e3b 2b3b 5c4b 3b2a S*3b 2a1b 1d2c |
| 5 | R0000007左 | 19 | ○ | B*4d 6b6a S*6b 6a5b 5d5c+ 5b4a 5c4b 4a4b 3g1e P*2d 1e2d 4b3a N*2c 3a2a 4d1a+ 2a3b 2d3c+ 3b4a 6b5a+ |
| 6 | R0000008右 | 3 | 複 | 7b6c+ 5c4c B*5d |
| 7 | R0000008左 | 13 | ○ | 6c7b 8c9b S*8c 9b9c 8c9d 9c9d R*9g S*9f 9g9f 9d8e 9f8f 8e7d R*7e |
| 8 | R0000009右 | 1 | 複 | B*2c |
| 9 | R0000009左 | 5 | ○ | 3c3b+ 2b3b G*4b 3b2a G*3b |
| 11 | R0000010左 | 5 | 複 | 4a8a 8c7c 8a7a 7c6c G*6d |
| 12 | R0000011右 | 1 | 複 | G*8c |
| 13 | R0000011左 | 5 | ○ | R*8a 8b9c G*8c 9c9d 8c8d |
| 14 | R0000012右 | 5 | 複 | G*5c 5b5a B*7c 6a6b 7c6b+ |
| 15 | R0000012左 | 5 | 複 | 6c7b 7a7b S*8c 7b6a G*6b |
| 16 | R0000013右 | 5 | 複 | 9e9d 9c9b 5d6e 8b8c 6e8c |
| 17 | R0000013左 | 5 | 複 | G*9b 8b7a 6c7c 7a6a S*6b |
| 18 | R0000014右 | 3 | 複 | 3c3b+ 2b1b G*2b |
| 19 | R0000014左 | 1 | 複 | G*2b |
| 20 | R0000015右 | 7 | 複 | B*4c 3b3c B*2b 3c2c G*2d 2c1b 2b1c+ |
| 21 | R0000015左 | 3 | 複 | 5d7b+ 6a5b G*4c |
| 22 | R0000016右 | 5 | 複 | 4e4c+ 5b4c 5e4c+ 4b4c 3e3c |
| 23 | R0000016左 | 1 | 複 | 5a4a+ |
| 24 | R0000017右 | 1 | ○ | R*2d |
| 25 | R0000017左 | 7 | 複 | 4d3c 2b3c 6e3b+ 3c2d 2f2e 2d1c S*1d |
| 26 | R0000018右 | 3 | ○ | G*1c 1d2d S*3c |
| 27 | R0000018左 | 1 | 複 | L*2b |
| 28 | R0000019右 | 7 | ○ | 5d4c+ 1d1c 2f1g 2e1f 1g1f 3b1d 1f1d |
| 29 | R0000019左 | 1 | ○ | 3c2d+ |
| 30 | R0000020右 | 1 | ○ | 4h4i |
| 31 | R0000020左 | 1 | 複 | G*1e |
| 32 | R0000021右 | 1 | ○ | N*2e |
| 33 | R0000021左 | 13 | ○ | 3b4c+ 3c2b 5e4d 2a3c 6a3a+ 2b3a 4c4b 3a4b S*4c 4b5a G*4b 5a6a 4b5b |
| 34 | R0000022右 | 13 | ○ | 9a7c+ 8d7c 7g9e 9d9e N*8e 7c8d G*9d 8d9d 4a9a G*9b 9a9b 9d8d G*9d |
| 35 | R0000022左 | 3 | 複 | 2c2b+ 2a2b G*3b |
| 36 | R0000023右 | 1 | 複 | L*1b |
| 37 | R0000023左 | 1 | 複 | G*3d |
| 38 | R0000024右 | 1 | 複 | G*5d |
| 39 | R0000024左 | 41 | ○ | B*9c 8d9c 8a9b 9c9b L*9d 8b9d L*9c 9b8b G*9b 8b7b N*6d 7b6a 6d5b+ 6a5b N*6d 5b4a G*5b 4a3a 5b4b 3a4b S*4c 4b5c 4c5b B*4c 2c4c 5c6d 4c6c 6d5e 6c6f 5e4e 6f4f 4e3d 4f3e 3d2c 1e2d 2c2b 3e3c 2b2a P*2b 2a1b B*2c |
| 40 | R0000025右 | 3 | 複 | 6c5c 9b6b G*7b |
| 41 | R0000025左 | 1 | 複 | B*7b |
| 42 | R0000026右 | 1 | ○ | 5b4b+ |
| 43 | R0000026左 | 9 | ○ | B*2e 3b3d 2e3d 4c3d G*2d 3d4c B*3d 4c3b R*3a |
| 44 | R0000027右 | 5 | 複 | B*4a 7d8d R*8b 8d9e G*9f |
| 45 | R0000027左 | 21 | ○ | B*2f 3e2e 4d2d 2e1f G*2g 1f2g 2f5c+ 2g3g 5c2f 3g2h G*2i 2h2i 2f1g P*2e 2d2e G*2f 2e2f G*2g 2f2g 2i1i G*1h |
| 46 | R0000028右 | 9 | ○ | 6e4g 2e3d 4g5f 3d2e S*3f 2e3f 4c4e+ 3f2e G*3f |
| 47 | R0000028左 | 9 | ○ | S*5c 5b4c G*4d 4c3b 4d3c 3b2a 8b8a+ 6b6a 8a6a |
| 48 | R0000029右 | 27 | ○ | B*7c 8b7c N*8e 8d8e S*8d 7c8d 9a8a+ 8d7c G*8d 7c6d 8d7d 6d5d P*5e 4f5e 4c4d 5d4d 8a4a 4d3c 4a4c 3c2b N*1d 2b1b 4c1c 1b1c G*2d 1c1b 2d2c |
| 49 | R0000029左 | 17 | ○ | S*7a 6b5a S*4b 5b4b 3c4b+ 5a4b 8b7b 3f7b G*3c 4b5b N*4d 5b6c 5e6d 6c6d G*6e 6d6c S*5b |
| 50 | R0000030右 | 15 | ○ | N*2d 2c2d 5c4b+ 3b2b G*1b 1a1b 4b3b 2b3b 1c1b+ 3b4c 1b4b 4c5d G*5e 5d6c G*5c |
| 51 | R0000030左 | 17 | ○ | 9a7a+ 6a7a G*7b 7a7b G*8c 7c8c S*9b 8c7c G*8c 7b8c 9b8c+ 7c8c G*8b 8c9c 8b9b 9c8c 3b8b |
| 52 | R0000031右 | 19 | ○ | 4b4a+ 3a4a 4c4b+ 5a4b G*4c 4b3a G*4b 3c4b 3e2c+ 2a3c 2c3b 4a3b 4c3b 3a3b B*1d 3b2a G*3b 2a1a 1e2c |
| 53 | R0000031左 | 13 | ○ | 6a7a 8b9b N*8d 8i8d+ P*9c 8d9c 7a9c 9b9c 9g8e 9c8b 6b7a 8b9b R*9c |
| 54 | R0000032右 | 15 | ○ | 6d3a 2b3a 7d7e 3a2b 7e6f B*3c 3d3c+ 3b3c R*3b 2b2a 1b1a+ 2a3b 4i4b+ 3b2b B*3a |
| 55 | R0000032左 | 1 | 複 | 2g1f |
| 56 | R0000033右 | 25 | ○ | 1a3c 3b3c P*2e 2d3e 3a3c 3e4f 3c3f 4f5e 3f5f 5e6d 5f5d 6d7c 5d5c 7c8d 5c8c 8d9e P*9f 9e9d 9h8f 7e8f 9f9e 9d9e 8c8f+ 9e8f G*9f |
| 57 | R0000033左 | 27 | ○ | 5c4a+ 4b4a 1h1a N*3a P*4b 4a5a 1a3a+ 5a6b 6d6c+ 6b6c 3a3c P*4c 3c4c 6c7b 5d5c+ 7b8b 4e4f 8b7a P*7b 7a8a N*7c 8a8b 7c6a+ 8b7b 5c6b 7b8a 6a7a |
| 58 | R0000034右 | 13 | ○ | 6b5c+ 5b5c 6a6c+ 5c4b 6c4c 4b3a 4c3c 4a3b 2i2b+ 3a4a 2b3b 4a5b G*6b |
| 59 | R0000034左 | 27 | ○ | 4e5d 5c5d G*5e 5d5e 7i6g 5e5f B*2i 5f6g 2a2g+ N*5g N*5i 6g7g 8f8g 9f8g 2g5g 7g8f 5g8g 8f9e 8g9g S*9f N*8g 9e8e 9g9f 8e9f S*9g 9f8e B*9f |
| 60 | R0000035右 | 7 | ○ | 1g1f 1d2c 1f1c+ 2c3c 1b2b+ 3c4c G*4b |
| 61 | R0000035左 | 5 | ○ | 6a5b 5a5b B*4a 5b5a 7b6a+ |
| 62 | R0000036右 | 21 | ○ | 9e8d 9d8d B*9f 7d8c B*5f G*7d 5f7d 7c7d 9b7b+ 8c9d G*9e 8d9e 7b7d G*8d 1e9e 9d9e G*8e 9e9f 7d7f R*8f 7f8f |
| 63 | R0000036左 | 7 | 複 | R*8e 8c7c N*6e 7c6b S*5c 6b5a S*5b |
| 64 | R0000037右 | 13 | 複 | B*5e 3b3c 1b2a+ 1a2a S*3b 2a1a R*2a 1a1b 2d2c+ 3a2c 2a2c+ 1b1a G*1b |
| 65 | R0000037左 | 5 | ○ | 6a6b 4d4b 6b4b 1b1a S*1b |
| 67 | R0000038左 | 11 | ○ | N*5c 5g5c+ P*4b 5c4b 4c4b+ 4a4b N*5d 4b3b R*4b 3b2a 4b1b+ |
| 68 | R0000039右 | 25 | ○ | 3e4c 5a4a G*3a 1a3a S*3b 4a3b 4c3a+ 3b3c R*4c 3c2b 4c4b+ 2b1c 4b1b 1c1b 3f2d 1b1c 2d1b+ 1c1b S*2a 1b1a G*2b 1a2b 3a3b 2b1a G*2b |
| 69 | R0000039左 | 1 | ○ | R*8d |
| 70 | R0000040右 | 9 | ○ | G*6f 7e8d L*8e 8d9c G*8d 9c9b 8d8c 9b8a 8c8b |
| 71 | R0000040左 | 3 | ○ | 7i6i 7a6c 6i6c+ |
| 72 | R0000041右 | 13 | ○ | P*8c 8d8c 7g7b 8b8a 7b7c+ P*7b 6c7b+ 8a9a P*9b 9a9b 7b8c 9b8a R*7a |
| 74 | R0000042右 | 17 | ○ | 2c2a+ 2h2a+ P*1b 2a1b 1c1b 1a1b P*1c 1b1c R*1a 1c2b 1a3a+ 2b1b N*2d 1b2c 3a2a 2c1c 2a1b |
| 75 | R0000042左 | 19 | ○ | S*1c 1b1c N*2e 3d2e G*2c 2b2c 4a2c 1c2c 3c3b 2c2b 4c3c 2b2a 3c2c 1a2b 4e3c 2a1a P*1b 2b1b 2c2a |
| 76 | R0000043右 | 23 | ○ | N*1c 1b1c B*1b 2a1b 2d2c+ 1a2c N*2d 1b2b B*1a 2b1a 3c3a B*2a P*1b 1a2b 2d3b+ 2a3b 3a1a+ 2b3c P*3d 3c4b 1a5a 4b5a G*5b |
| 77 | R0000043左 | 13 | ○ | 3d3c 2c2b 3c3b+ 2b1c 4e4f 1c1b P*1c 1b1a 4f5e 5c4d 5e4d 2a2b G*1b |
| 78 | R0000044右 | 21 | ○ | P*2b 2a2b 4c3c 2b2a 3f5d 4d5d 3c2b 2a2b 1e3c 2b3b 3c4b+ 3b2a P*2b 2a2b 3d3c+ 2b2a 4b3b 3a3b P*2b 2a3a 4h4b+ |
| 80 | R0000045右 | 15 | ○ | 3b2b 1b2b 2d2c 2b1a P*1b 1a1b N*2d 1b1a 2c2b+ 2a2b 3e2c 2b2c P*1b 1a2b 4a3b |
| 81 | R0000045左 | 5 | ○ | S*3b 3a3b B*4c 3b2c 5a2d |
| 82 | R0000046右 | 11 | 複 | P*6c 6b6c 4d5d 6c6b G*6c 6b7a 8b8a+ 7a8a 6c7b 8a9a G*8a |
| 83 | R0000046左 | 1 | 複 | B*6g |
| 84 | R0000047右 | 11 | ○ | P*3g 3f3g 1e2f 3g3h 5h4i 3h4i 2f2i S*3i 2i3h 4i5i 3h5h |
| 85 | R0000047左 | 5 | ○ | R*7g 8g9h B*2a 9h8h B*7i |
| 86 | R0000048右 | 11 | ○ | 9e8f 9d8f 9i9h 9g9h 9f8g 9h8i G*9i 8i9i S*8h 9i8i G*9i |
| 87 | R0000048左 | 3 | ○ | R*4h 5h6i R*8i |
| 88 | R0000049右 | 11 | ○ | 8c8a+ 7a8a 6c6a+ L*7a P*8b 8a8b 7e8c+ 8b9a 6a7a 5d8a 8c8b |
| 89 | R0000049左 | 5 | ○ | R*1c 1a2a 1c2c+ 2a1a G*1b |
| 91 | R0000050左 | 27 | ○ | 3b4c+ 4b4c 5f6e 5c6e S*5d 4c4b P*4c 4b3a 2b2a+ 3a2a R*1a 2a2b P*2c 2b3b 1a4a+ 5a4a 2c2b+ 3b2b L*2d 2b3a P*3b 4a3b 1d3b+ 3a3b R*2b 3b4a 2b4b+ |
| 92 | R0000051右 | 1 | 複 | G*7f |
| 93 | R0000051左 | 17 | 複 | P*6f 7e6f S*5d 6e6d P*6e 6f6e 5d6c+ 6b6c 4c6c+ 6d6c G*5c 6c7b 5a5b+ R*6b 5b6b 7b8c 6b8b |
| 94 | R0000052右 | 5 | ○ | 3f4g 5h4h 6g5h 4i5i B*6h |
| 95 | R0000052左 | 11 | ○ | 4f6h 6g6h G*4i 5h4i G*6i 6h6i 4d5e G*5g 5e5g G*5h 5g5h |
| 96 | R0000053右 | 11 | ○ | 1d2e 2f2e R*1d S*1e 1d1e 1f1e 3c1c+ R*1d 1c1d 1e1d R*1c |
| 97 | R0000053左 | 21 | ○ | G*8b 9c8b 7a8b+ 9b8b 6b7a 8b7a 4c6a+ 7a8b R*6b S*7b 6a7b 8c7b 6b7b+ 8b7b 7e7d S*7c S*8c 7b6a P*6b 6a5a S*5b |
| 98 | R0000054右 | 15 | ○ | B*6e 5f6e 4g4e 6e5d 7g5e 5d6c 4e4c+ B*5c 5e5d 6c7c G*8c 7c6b 4c3b 6b5a 3b5b |
| 99 | R0000054左 | 13 | ○ | S*2c 3b2a B*7f 6d6e 7f6e 5c5d 6e5d R*4c 5d4c+ 4a4c R*2b 2a1a 2b1b+ |
| 100 | R0000055右 | 13 | ○ | N*4d 4b4d L*5c 7e5c 4e5c+ 5b5c B*3a 1a3a B*4b 5c4b G*4c 4b5a 5e6c |
