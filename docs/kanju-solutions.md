# 将棋貫珠: 詰みを證明した圖（2026-11-29・DF-PN）

`docs/kanju-dfpn.txt` から生成。手數は**證明深さ**（plies）で、全應手を覆う最小値。
初手一意は `docs/kanju-unique-dfpn.txt`（unique / multiple）。
手順は DF-PN が返した主變化で、打ち歩詰めを含まない。

| 圖 | 頁 | 手數 | 初手一意 | 手順 |
|---|---|---|---|---|
| 1 | R0000005左 | 9 | 複 | R*5c 5a4b B*3a 4b3a 5c3c+ B*3b N*2c 3a2a G*1a |
| 2 | R0000006右 | 3 | ○ | G*3c 2b1b B*2c |
| 4 | R0000007右 | 3 | ○ | 1f2d 1b2b S*1a |
| 6 | R0000008右 | 5 | 複 | 6b5a+ 5b6c G*6b 6c5d L*5f |
| 7 | R0000008左 | 13 | ○ | R*8b 5b5c G*5b 5c6d N*5f 6d7c G*7b 7c7d 7h8f 7d8e 8b8c+ P*8d 8c9d |
| 8 | R0000009右 | 9 | 複 | R*2i 1c2d 2i2d 2c3b 2d2a+ 3b4b 2a1b 4b3a G*3b |
| 10 | R0000010右 | 7 | 複 | 5a1a+ 1c2d S*3e 2d3e B*4d 3e2d B*3e |
| 11 | R0000010左 | 39 | ○ | 7b8c+ 8b8c 1b9b 9c8d R*8e 8d7c 9b8b+ 7c6d 8e6e 6d5c 8b5b 5c4d 6e4e 4d3c 5b2b 3c2d 4e2e 2d1d 1f1e 2f1e 2b1c 1d1c 2e1e 1c2d 1e1c+ 2d3e 1c1e 3e4d S*5e 5d5e 5f5e 4d3c 3g2e 3c4b G*5b 4b3b 1e1b R*2b 1b2b |
| 12 | R0000011右 | 21 | ○ | 1d1c 1b2a P*2b 2a2b 4d3c 2b2a 3c2b 2a2b 2f4d 2b2a N*3c 4a3c P*2b 2a2b 4d3c+ 2b2a 3c2b 2a2b N*1d 2b2a 2e3c |
| 13 | R0000011左 | 17 | ○ | 8b8a 9b9c 8a9b+ 9c9b 7c8b+ 9b8b 5c8c 8b9a P*9b 9a9b N*8d 9b9a 8c9c+ 7a9c P*9b 9a8a 6a7b+ |
| 16 | R0000013右 | 5 | ○ | 2b2a 1b2a 4c3b 2a1b 3c2c |
| 19 | R0000014左 | 55 | ○ | 7a8b+ 8a8b 2f7a 8b8a P*8b 8a9b P*9c 9b9c 1g3i 3f3i+ 8b8a+ 9c8d 7a6b 8d9c G*8d 8c8d 6b7a 9c8c 7a8b+ 8c7d P*7e 7d6e 8b5e 6e7f 5e7g 7f6e 6i5g 6e6d 7g5e 6d5c 5g6e 5c5b 6a6b 5b6b 5e4d 6b6a 8a7a 6a5b 6e5c+ 5b4a 5c4b 4a4b 3d4c 4b4a P*4b 4a3a 1a2a 3a2a 1b1a+ 2a3a 4d2b 3a2b 1i1b+ 2b3a 1a2a |
| 20 | R0000015右 | 5 | 複 | 5g5f 5e5d B*6e 5d6d B*5e |
| 22 | R0000016右 | 1 | ○ | 1c1b+ |
| 23 | R0000016左 | 19 | ○ | B*8a 7b8b 6b7c 8b7c 4b7b+ 7c6d P*6e 6d6e 6g7f 6e6d 7b6b 6d7d 6b6e 7d7c 6e6c 7c8b 6c7b 8b9a 7b9b |
| 24 | R0000017右 | 17 | ○ | 1b1c+ 2c3d 1c4c 3d4c G*3d 4c3b B*2c 3b2b 4e3c+ 2b1a G*1b 2a1b 2c1b+ 1a1b 2e1c+ 1b1a S*1b |
| 25 | R0000017左 | 13 | ○ | B*9d 8c7d S*7e 7d7c 6h4f R*6d 4f6d 6b6d R*8c 7c7b 5c6c 7b6a N*7c |
| 29 | R0000019左 | 17 | ○ | 4b4e+ 5d5c 4e5e 5c4b S*4c 3b4c 5e5b 4b3c N*4e 3c4d 5b5e 4d3e 5e4f 3e4d B*2f B*3e 4f5e |
| 30 | R0000020右 | 25 | ○ | 6d6c 5b6c 7f7c+ 6c7c S*7d 7c8d 6i8i G*8g N*9f 8d9c 5c7a R*8b 7a8b+ 9c8b G*7c 8b9c R*9a B*9b 9a9b+ 9c9b P*9c 9b9c B*7a R*8b 7a8b+ |
| 31 | R0000020左 | 5 | 複 | 6b7a+ 8a8b 9b8b+ 5b5a R*5b |
| 33 | R0000021左 | 5 | ○ | 5d6d 7c6d 5c5f+ 5g5f+ 4b6d+ |
| 34 | R0000022右 | 5 | ○ | G*2e 3d2e 3f2e 1d1e G*1d |
| 35 | R0000022左 | 9 | ○ | P*9e 9d8c 6c7d+ 8c7d 5f6e 7d8d 6e7e 8d7c S*7d |
| 36 | R0000023右 | 9 | 複 | R*2c 2d3d B*6a 3d4d S*5e 4d5c 2c3c+ 4b4c S*6d |
| 39 | R0000024左 | 9 | 複 | 6f7f 7g8g 7f8f 8g9g 7i8h 9g9h 8h9i 9h9i G*8i |
| 40 | R0000025右 | 17 | ○ | 6f5e 4d5e 4i4f 5e4f B*5e 4f5e S*4d 5c4d S*4f 5e4f G*4g 4f5e 4g5f 5e5f 5h5g 5f5e N*4g |
| 42 | R0000026右 | 45 | ○ | 3f3g 2g2f N*1h 1i1h 3g2g 2f2g B*6c R*5d 6c5d+ N*3f 5d3f 2g1g 2i1h 1g2h P*2i 2h3h P*3i 3h4i 3f5h 4i5h G*5i 5h6g 5i6h 6g7f 6h7g 7f8e 7g8f 8e9d 8f9e 9d9c 9e8d 9c9b R*9c 9b8b 9c7c+ 8b9a 7c9c 8a9b N*8c 9a8a 9c9b 8a9b G*9a 9b8b R*9b |
| 43 | R0000026左 | 11 | ○ | P*8h 9g8h 5h7f 7e7f 7g7f 8g8f P*8g 8h8g 7f7e 8f8e 3h7d |
| 44 | R0000027右 | 5 | ○ | 1g2h 3h4g 2h4h 4g3f 4h3g |
| 46 | R0000028右 | 3 | ○ | 6b1b+ 3a1c 1b1c |
| 48 | R0000029右 | 19 | ○ | 1c2d+ 2e2d 2b2d 3c2d G*3e 3d2c 3e2d 2c3b R*2b 3b2b S*2c 2b3a G*3b 4b3b 2c3b+ 3a3b G*2c 3b2a G*2b |
| 49 | R0000029左 | 15 | ○ | G*7e 7f7e G*6d 7b6d 6a8c+ 7d8c G*7c 8c9b N*8d 9b8a 8e9c 8a7a 4b5c+ B*6b 7c7b |
