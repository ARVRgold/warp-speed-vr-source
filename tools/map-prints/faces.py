"""The race map's rival faces: the band's five stickers (tools/speed-ui/v030/icons.py) and the three headliners drawn here, in one atlas
(4 x 2 cells of 128 px, in SkyjackRacers.Roster order).   faces.py OUT.png     env warp_art"""
import os, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../speed-ui/v030')
import icons
from icons import *
ART = HERE + '/../../Assets/Ashfall/Integration/Playable/UI/Resources/Warp030/icons/'

def i_conductor(a):                                                                                       # the maestro: a white rooster with a blood-red comb, looking down its beak
    for x, y, r in ((70, 74, 25), (104, 44, 29), (146, 40, 28), (180, 66, 24)): a.circle(x, y, r, C, K, 10)
    a.path('M62 78Q128 44 190 74L186 104L66 104Z', C)
    a.blob([(126, 66), (180, 82), (200, 128), (186, 176), (206, 232), (128, 220), (50, 232), (70, 176), (56, 128), (76, 82)], W, K, 11)
    for m in (-1, 1): a.brush([(128 + m * 34, 206), (128 + m * 52, 222), (128 + m * 62, 240)], [4, 12, 3], K); a.oval(128 + m * 17, 208, 15, 27, C, K, 9, m * 8)
    for m in (-1, 1): a.path('M%d 122L%d 92L%d 128Q%d 152 %d 142Z' % (128 + m * 16, 128 + m * 60, 128 + m * 62, 128 + m * 44, 128 + m * 20), K); a.circle(128 + m * 41, 126, 9, C); a.circle(128 + m * 41, 126, 4, W)
    a.poly([(98, 140), (128, 122), (158, 140), (134, 200), (122, 200)], K); a.poly([(108, 146), (128, 134), (148, 146), (128, 158)], W); a.poly([(112, 160), (128, 168), (144, 160), (129, 188)], W)
def i_feedback(a):                                                                                        # the swarm: a bee that is all eyes and teeth
    for m in (-1, 1): a.curve([(128 + m * 26, 70), (128 + m * 42, 30), (128 + m * 78, 22)], K, 14); a.circle(128 + m * 82, 24, 14, C, K, 8)
    for m in (-1, 1): a.blob([(128 + m * 74, 130), (128 + m * 116, 92), (128 + m * 122, 134), (128 + m * 104, 172)], W, K, 9); a.gouge(128 + m * 84, 134, 128 + m * 110, 118, 5, K)
    a.blob([(128, 54), (188, 78), (206, 138), (182, 198), (128, 236), (74, 198), (50, 138), (68, 78)], C, K, 12); a.path('M108 62L148 62L141 104L115 104Z', K); a.path('M72 196Q128 226 184 196L170 214Q128 236 86 214Z', K)
    for m in (-1, 1):
        a.blob([(128 + m * 20, 112), (128 + m * 48, 88), (128 + m * 74, 118), (128 + m * 58, 156), (128 + m * 26, 146)], K); a.circle(128 + m * 54, 112, 9, W); a.circle(128 + m * 36, 134, 5, C); a.circle(128 + m * 52, 138, 4, C)
        a.brush([(128 + m * 8, 104), (128 + m * 44, 78), (128 + m * 78, 82)], [16, 14, 4], K)
    a.path('M80 170Q128 190 176 170Q170 206 128 206Q86 206 80 170Z', W, K, 8); [a.line(96 + i * 16, 176 + 4 * math.sin(math.pi * (i + 1) / 6), 96 + i * 16, 202, K, 5) for i in range(5)]
def i_encore(a):                                                                                          # the frontman: a red bat that wants one more song
    for m in (-1, 1): a.path('M%d 150Q%d 108 %d 74L%d 116L%d 112L%d 150L%d 156L%d 192Q%d 176 %d 190Z' % tuple(128 + m * v if i % 1 == 0 else v for i, v in enumerate((40, 76, 122, 118, 124, 110, 118, 92, 70, 44))), K, W, 5)
    for m in (-1, 1): a.poly([(128 + m * 20, 88), (128 + m * 36, 12), (128 + m * 78, 100)], C, K, 11); a.poly([(128 + m * 36, 82), (128 + m * 42, 40), (128 + m * 62, 94)], K)
    a.blob([(128, 74), (178, 88), (196, 136), (176, 190), (128, 224), (80, 190), (60, 136), (78, 88)], C, K, 12); a.path('M112 80L128 120L144 80Z', K)
    for m in (-1, 1): a.path('M%d 136L%d 104L%d 132Q%d 156 %d 150Z' % (128 + m * 14, 128 + m * 60, 128 + m * 56, 128 + m * 40, 128 + m * 18), W, K, 8); a.circle(128 + m * 38, 133, 6, K)
    a.poly([(114, 154), (142, 154), (135, 168), (121, 168)], K); a.path('M78 172Q128 196 178 172Q168 214 128 214Q88 214 78 172Z', K); [a.poly([(x, y), (x + 20, y + 2), (x + 10, y + 30)], W) for x, y in ((88, 178), (148, 180))]; [a.poly([(x, 186), (x + 10, 186), (x + 5, 197)], W) for x in (112, 123, 134)]

def main():
    out = sys.argv[1]; S = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); icons.BAND.update(conductor=0xFF3A2A, feedback=0x9DFF4D, encore=0xFF2A48)
    for n, fn in (('conductor', i_conductor), ('feedback', i_feedback), ('encore', i_encore)): setattr(icons, 'i_' + n, fn)
    for i, n in enumerate('treble bass alto tenor reed conductor feedback encore'.split()):
        im = Image.open(ART + n + '.png').convert('RGBA') if i < 5 else icons.make('icons', n)
        if len(sys.argv) > 2 and i >= 5: im.save(sys.argv[2] + '/' + n + '.png')
        p = np.asarray(im, np.float32) / 255; p[..., :3] *= p[..., 3:]; im = Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').resize((124, 124), Image.LANCZOS); q = np.asarray(im, np.float32) / 255
        q = np.dstack([q[..., :3] / np.maximum(q[..., 3:], .02), q[..., 3]]); q[..., :3] = np.where(q[..., 3:] < .02, [.87, .83, .75], q[..., :3]); S.paste(Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'), (i % 4 * 128 + 2, i // 4 * 128 + 2))
    S.save(out)
if __name__ == '__main__': main()
