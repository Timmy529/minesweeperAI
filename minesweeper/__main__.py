from minesweeper.sprites import (
    TileBuilder,
    TileSheets,
    ScoreBuilder,
    ScoreSheets,
    FaceBuilder,
    FaceSheets,
)
from minesweeper import core
from pygame.locals import QUIT, KEYDOWN, K_ESCAPE, MOUSEBUTTONUP, MOUSEBUTTONDOWN
from os.path import exists
import argparse
import pygame
import sys

sys.stdout = None

sys.stdout = sys.__stdout__

try:
    from .user_interface import UserInterface
    from .util import HighScoreInit, HighScoreShow, HighScoreUpdate
except ImportError:
    from user_interface import UserInterface
    from util import HighScoreInit, HighScoreShow, HighScoreUpdate


def init(mainf):
    def initf(board: core.Board):
        setup()
        mainf(board)
        teardown()

    return initf


def setup():
    HighScoreInit()
    pygame.init()
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_caption("Pygame - Minesweeper AI")


def teardown():
    pygame.quit()


def parse_args():
    parser = argparse.ArgumentParser(
        description="""
    Minesweeper

    basic        : 10 x 10   - 10 mines
    intermediate : 16 x 16   - 40 mines
    expert       : 16 x 30   - 99 mines
    custom       : ROWSxCOLS - MINES mines
    """,
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "difficulty",
        type=str,
        choices=["basic", "intermediate", "expert", "custom"],
        default="basic",
    )
    parser.add_argument("--rows", type=int, default=10)
    parser.add_argument("--cols", type=int, default=10)
    parser.add_argument("--mines", type=int, default=10)
    parser.add_argument(
        "--tile-sprite",
        type=str,
        choices=TileSheets.__sheets__,
        default=TileSheets.two_thousand,
    )
    parser.add_argument(
        "--score-sprite",
        type=str,
        choices=ScoreSheets.__sheets__,
        default=ScoreSheets.two_thousand,
    )
    parser.add_argument(
        "--face-sprite",
        type=str,
        choices=FaceSheets.__sheets__,
        default=FaceSheets.two_thousand,
    )
    parser.add_argument("--sprite", type=str, choices=FaceSheets.__sheets__)
    parser.add_argument("--show-high-score", nargs=0, action=HighScoreShow)
    return parser.parse_args()


@init
def main(board: core.Board):
    tile_sprite = TileBuilder(TileSheets(TileSheets.two_thousand))
    score_sprite = ScoreBuilder(ScoreSheets(ScoreSheets.two_thousand))
    face_sprite = FaceBuilder(FaceSheets(FaceSheets.two_thousand))
    game(
        UserInterface(
            board,
            lambda x: HighScoreUpdate("expert", x),
            tile_sprite=tile_sprite,
            score_sprite=score_sprite,
            face_sprite=face_sprite,
        )
    )


def game(ui: UserInterface):
    clock = pygame.time.Clock()
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                return
            ui.event_handler(event)
        if ui.draw():
            pygame.display.flip()


if __name__ == "__main__":
    main()
