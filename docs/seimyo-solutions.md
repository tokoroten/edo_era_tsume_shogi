# 将棋精妙: 詰みを證明した圖（2026-11-29・DF-PN）

`docs/seimyo-dfpn.txt` から生成。手數は**證明深さ**（plies）で、全應手を覆う最小値。
初手一意は `docs/seimyo-unique-dfpn.txt`（unique / multiple）。
手順は DF-PN が返した主變化で、打ち歩詰めを含まない。

| 圖 | 頁 | 手數 | 初手一意 | 手順 |
|---|---|---|---|---|
| 4 | R0000008右 | 9 | ○ | 7d7c+ 7b7c 7a7b+ 8b9c N*8e 9c8d 7b7c 8d9e B*8f |
| 6 | R0000009右 | 5 | 複 | 6a8a+ 8b9c 9e9d 9c9d G*8d |
| 7 | R0000009左 | 13 | ○ | 2c1b 1a1b 2e1c+ 1b1c 1h1g N*1f 1g1f P*1e 1f1e 1c2b G*2c 2b2a 2c1b |
| 8 | R0000010右 | 9 | ○ | 7a8b+ 9a8b 9d9c+ 8a9c 8i8c+ 8b9a 7d7a B*8a 7a8b |
| 9 | R0000010左 | 1 | ○ | G*2a |
| 10 | R0000011右 | 3 | ○ | 3i4i 3a4c 4i4c+ |
| 11 | R0000011左 | 5 | ○ | 7c8d+ 8e9e 7a7e+ P*8e 7e8e |
| 13 | R0000012左 | 9 | ○ | 2d2c 2b1a P*1b 1a1b 1f2d 1b1a 1h1c P*1b 2d1b+ |
| 14 | R0000013右 | 11 | ○ | 6d6c+ 7b6c 6i6e 6c7b S*7c 7b8c 7c8d+ 8c7b 8d7c 7b7a 6b6a+ |
| 15 | R0000013左 | 1 | ○ | 1h2f |
| 16 | R0000014右 | 11 | ○ | 5f6e 7d6e 8f7e 6d7e 5b8e+ 7e6d 8e7e 6d7e 7g8f 7e6d 8f7e |
| 17 | R0000014左 | 13 | ○ | P*2c 2d2c 3g3b 2b2a 3b3c+ 2a1a 4c2a+ 1a2a 3c2c 4d2b 2e1c 2a1a R*1b |
| 19 | R0000015左 | 13 | ○ | B*3c 4a3c 3d3c+ 4b3c 4c3d+ 3c4b 1d1b+ B*3b S*3c 4b5a 3d6a 5a4a 1b3b |
| 20 | R0000016右 | 9 | 複 | 5e4d 5c6b 5f5c+ 6b7b P*7c 7b6a 2a4c+ 5a5b 5c5b |
| 21 | R0000016左 | 17 | ○ | S*8b 9c9b 8c9a+ 9b8b 6b7c+ 8b7c 8f7e 6e7e 3b7b 7c6c 6g7e 6c6d G*6c 6d5d 7b7d+ R*6d 7d6d |
| 22 | R0000017右 | 23 | ○ | 2c3d+ 2e3d 9g4b 3c4b 2f2b S*3b 2b3b+ 4b5c 3b5b 5c6d 5b5d 6d7e 5d7d 7e8f 7d8e 8f9g S*8h 9g9h P*9i 8i9i 8h9i 9h9i G*8i |
| 23 | R0000017左 | 11 | ○ | 4c8c+ 8b9a 8c9d 8a9c P*9b 9a9b 9e8c+ 9b8a 7i7b+ 8a9a 7b8b |
| 25 | R0000018左 | 25 | ○ | G*7b 7d7b 6a7b+ 7a7b 9f6c 7b8b R*7b 8b9c 7b9b 9c8d P*8e 8d7c 9b7b 7c6d 7b7d+ 6d5e 7d5d 5e4f 5d4e 4f3g 4e4g 3g2f 4g2g 2f3e G*4e |
| 26 | R0000019右 | 13 | ○ | 5c1c 2a1c P*1b 1a1b G*2c 1b1a 2c2b 1a2b 3e2c+ 2b1a P*1b 1a2a 4a3b+ |
| 32 | R0000022右 | 21 | ○ | P*9b 9a9b 6a8c 9b8b 8c7b+ 8b9a P*9b 9a9b 8d8c+ 9b9a 8c8b 9c8b P*9b 9a9b 6d9d 8b9c N*8d 9b9a 9d9c+ 8a9c S*9b |
| 33 | R0000022左 | 31 | ○ | S*1d 1c1d G*2d 3d2d 2e2d 1d1c 2d1d 1c2c 1d1c 2c3b G*3c 3b3a 3c4b 3a4b 1c4c 4b3a P*3b 3a3b N*2d 3b3a 4c3c+ 3a4a 2d3b+ 4a5b 3b4b 5b6a 3c3a P*4a 3a4a G*5a 4a5a |
| 34 | R0000023右 | 9 | ○ | 5d6d 7d7e 6d7d 7c7d 5e9a+ G*6e B*9c 8c8d 9c8d+ |
| 36 | R0000024右 | 9 | ○ | 2b3c+ 4c3c 2d3b+ 3c2d 7e4b+ S*3c 4b3c 2d2e 1b1e+ |
| 37 | R0000024左 | 19 | ○ | 5f6e 7f6e N*5f 6e5f 4d5c 6d5c 4b4c 5c6d 4c4d 6d7c 4d7d 7c8c 7d8d 8c9b P*9c 9b9c 9e9d 9c9b 8d8c+ |
| 39 | R0000025左 | 13 | ○ | 2b3c+ 4a3c 1a2b+ 2c2b 1d1b 2b2c 1b1d+ 2c2b P*2c 2b3a 1d1a 3a3b 1a2b |
| 44 | R0000028右 | 17 | ○ | 8c8a+ 8h8a+ P*9b 8a9b 9c9b 9a9b P*9c 9b9c N*8e 9c8b R*7b 8b8a 7b7a+ 8a9b P*9c 9b8c 7a7b |
| 49 | R0000030左 | 25 | ○ | 7a8b+ 8a8b 7d7c+ 7b7c 4d7a 8b8a 9f6c 5d6c P*8b 8a9b P*9c 9b9c 8b8a+ 9c8d 7a9c+ 8d9c N*8e 9c9b 8a8b 9b8b 7e7c+ 8b9b P*9c 9b8a 7c7a |
| 52 | R0000032右 | 7 | ○ | 5c6d+ 6c6d 8b6d+ 6e5f 5e4f B*5e 5a5e |
| 53 | R0000032左 | 13 | ○ | 1b3b+ 2a1a 3b3a 1a1b P*1c 1b1c 3a1a 1c2d 9g4b+ 2d3d 1a1d L*2d 1d2d |
| 54 | R0000033右 | 23 | ○ | 4b3c 2b3c 6b3b 3c4c 3b3e+ 2c2a P*4d 4c4b 6e5c+ 4b5c 3e3c 5c6d S*6e 6d7e 3c7c B*7d 7c7d 7e6f 7d7f 6f5g P*5h 4g5h 7f5f |
| 56 | R0000034右 | 17 | ○ | 4f4e 6e4e 3h4f 4e4f 3e2c N*3f P*3e 3d2d P*2e 2d1d 2c1a+ 1d1c 3b1d+ 1c1d 2f1e 1d1c 1e2d |
| 57 | R0000034左 | 23 | ○ | N*9c 9b9c B*9b 8a9b 8d8c+ 9a8c N*8d 9b8b B*9a 8b9a 7c7a B*8a P*9b 9a8b 8d7b+ 8a7b 7a9a+ 8b7c P*7d 7c6b 9a5a 6b5a G*5b |
| 59 | R0000035左 | 3 | ○ | 5e4e 6f5f 3c5e+ |
| 60 | R0000036右 | 19 | ○ | P*1b 1a1b B*2c 1b1a P*1b 1a2b N*1d 1c1d 2c3b+ 3c3b B*4d 2b1b 3e2c+ 3b2c 2d2c+ 1b2c 4d3c+ 2c1b G*1a |
| 67 | R0000039左 | 3 | ○ | 2f3e 4e3e G*3f |
| 69 | R0000040左 | 11 | ○ | 7a7c 8c9d 7c7d 9d8c P*8d 8c9d N*8f 9d9c 7d7c+ 8b8c 7c8c |
| 70 | R0000041右 | 21 | ○ | 8c8b+ 9a8b 6b7b 8b9c P*9d 9c8d 7a8a+ P*8c 6f7e 8d8e 8a8c 8e9f L*9i 3h9h+ 9i9h 9f8g 8f7d 8g9h R*7h L*8h 8c8h |
| 72 | R0000042右 | 9 | ○ | P*8b 8a8b 7d7c+ 8b8a 6c7b 7a7b P*8b 8a7a 6h6b+ |
| 74 | R0000043右 | 15 | ○ | 7c8d+ 8c8d 7d7c B*6d 5d6d 8d8c 6d7d 8c9c P*9d 9c8b 7c7b+ 8b9a 7b8a 9a8a 7d7a |
| 76 | R0000044右 | 1 | ○ | G*7a |
| 77 | R0000044左 | 13 | ○ | 2c2b+ 2a2b 2e1c+ 2b3c 1d2c+ 3c4d 1f4f 4d5d 7f6e 5d6c G*6d 6c5b L*5c |
| 80 | R0000046右 | 23 | ○ | 9c7a 8g9h P*9c 9b8c P*8d 8c7b 5b6c 7b6c 2b6b+ 6c5d 6b5c 5d4e 5c4d 4e3f 4d3e 3f2g L*2i R*2h 3e2f 2g3h 2f2h 3h4i R*4h |
| 81 | R0000046左 | 21 | ○ | 4e5c+ 4b5c 4i4c 5c6d 4c6c 6d7e P*7f 7e7d 6c6a+ 7d8c 6a8a N*8b S*7d 8c9c 9e9d 9c9d 7d8e 9d8c 5b7d+ 8c9c 7d8d |
| 83 | R0000047左 | 15 | 複 | 5a6b+ 7c6b N*4d 5b6a 1b1a+ S*5a 4d5b+ 6a5b G*6c 6b6c 3b4a+ 5b6b 4a5a 6b7b L*7c |
| 84 | R0000048右 | 35 | 複 | 4a5b+ 5a5b 1b5b+ 6a5b 4c4b+ 5b6a S*6b 6a6b 1g5c 6b5c 4h4c 5c6d P*6e 6d5d 4c4e+ 5d5c 4e4c 5c6b 4b5b 6b7a 4c4a 7a8b 4a9a 8b9a 9e8c+ R*9g 9i9g P*9e 9g9e R*9d 9e9d B*9c 9d9c 9a8a R*9a |
| 85 | R0000048左 | 3 | ○ | 5f3d 4d5f 9f5f |
| 88 | R0000050右 | 19 | ○ | 8d8c+ 9a8c 8b9c+ 9b9c 7e8d 9c8b 7c7b+ 7a7b 7d7b 8b9a P*9b 9a8a P*8b 8a9b P*9c 9b9a 7b7a+ B*8a 7a8a |
| 89 | R0000050左 | 23 | ○ | 2a1b 1a1b 3e2c+ 1b2c 1e2d 2c1b 1c3a S*1g 2d1c 1b1a P*1b 1a2a 4d3b+ 2a3b 4c4b+ 3c4b 3a2b+ 3b4c 2b4d 4c5b 5f6d 6c6d 7c6b |
| 92 | R0000052右 | 11 | 複 | 2b2a+ 2h2a+ P*1b 2a1b 1c1b 1a1b 4e3c+ 1b1a P*1b 1a2a R*1a |
| 95 | R0000053左 | 15 | ○ | 2c2b+ 1b2b G*2c 2b2a L*2b 2a1a P*1b 1f1b 2c1b 1a1b B*2c 1b1c R*1b 1c2d 1b1d+ |
| 97 | R0000054左 | 27 | ○ | 5c6b+ 5b6b B*5c 6b5b 7a7b 5b5c P*5d 5c6c 6e7d 6c7b 6h6c+ 7b8b G*7b 8b9a P*9b 9a9b 7d8c+ 9b8c 6c7c 8c9b 9f8d 9b9a 7b8b 9c8b P*9b 9a8a 7c7b |
| 98 | R0000055右 | 41 | ○ | 3b2c+ 1b2c 9d1d 2c1d 1e3c 2i1i P*1e 1d2c 7b2b+ 2c3d 2b2d 3d4e 2d4d 4e5f 4d5e 5f6g 5e6f 6g7h 6f7g 7h8i G*9i 8i9i 7g7i 9i9h 7i9i 9h8g 9i8h 8g7f 8h7g 7f6e 7g6f 6e5d 6f5e 5d4c 5e4d 4c3b 4d4b 3b2c S*1d 2c3d 4b4d |
