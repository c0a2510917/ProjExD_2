import os
import pygame as pg
import random
import sys
import time


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP:(0, -5),
    pg.K_DOWN:(0, 5),
    pg.K_LEFT:(-5, 0),
    pg.K_RIGHT:(5, 0)
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect（Surfaceじゃない）
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみ出し判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみ出し判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:  # 演習1：ゲームオーバー画面
    """
    引数：screen Surface
    戻り値：なし
    機能：
    画面のブラックアウト，GameOverの表示，
    こうかとんの表示，5秒後に自動的に終了する
    """
    bk_bg_img = pg.Surface((WIDTH, HEIGHT))  # 空のSurfaceの作成（black_back_ground）
    bk_bg_img = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)  # pg.SRCALPHA を指定すると、Surfaceでピクセルごとの透明度を扱える
    pg.draw.rect(bk_bg_img, (0, 0, 0, 100), (0, 0, WIDTH, HEIGHT))

    # フォントSurfaceの作成と配置
    font = pg.font.Font(None, 80)
    txt = font.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = WIDTH//2, HEIGHT//2
    bk_bg_img.blit(txt, txt_rct)

    # こうかとんの配置
    kk_cry_img = pg.image.load("fig/8.png")
    kk_cry_img = pg.transform.rotozoom(kk_cry_img, 0, 1)
    kk_cry_rct = kk_cry_img.get_rect()
    # 左側の配置
    kk_cry_rct.centery = HEIGHT // 2
    kk_cry_rct.right = txt_rct.left - 10
    bk_bg_img.blit(kk_cry_img, kk_cry_rct)
    # 右側の配置
    kk_cry_rct.left = txt_rct.right + 10
    bk_bg_img.blit(kk_cry_img, kk_cry_rct)

    screen.blit(bk_bg_img, [0, 0])

    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:  # 演習2：爆弾の拡大，加速
    """
    引数：なし
    戻り値：タプル（爆弾のサイズlist，爆弾の加速度list）
    爆弾のサイズlist：サイズをr倍したpg.Surfaceを格納list
    爆弾の加速度list：1～10までのint型を格納したlist
    """
    bb_imgs = list()
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        bb_img.set_colorkey((0, 0, 0))

        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1,11)]

    return bb_imgs, bb_accs


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")  
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 空のSurfaceの作成
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円の描画
    bb_img.set_colorkey((0, 0, 0))  # 黒部分の透過
    bb_rct = bb_img.get_rect()  # 爆弾Rectの取得
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期横座標
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期縦座標
    # bb_rct.center = 200, 100  #Debug用
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0

    # 演習2 init_bb_imgs()の呼び出し
    bb_imgs, bb_accs = init_bb_imgs()

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        if kk_rct.colliderect(bb_rct):  # こうかとんが爆弾とぶつかったら
            print("Game Over")
            gameover(screen)
            return  # ゲームオーバー

        avx = vx*bb_accs[min(tmr//100, 9)]
        avy = vy*bb_accs[min(tmr//100, 9)]
        bb_img = bb_imgs[min(tmr//100, 9)]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height

        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # こうかとんのはみ出し判定
            # 縦か横のどちらかがはみ出ていたら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 更新前に戻す
        
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)  # 爆弾のはみ出し判定
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1

        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img, bb_rct)  # 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
