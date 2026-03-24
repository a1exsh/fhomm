import pygame

import fhomm.ui
from fhomm.game.monsters import MONSTERS, WIP_ICN_MONSTERS
from fhomm.render import Pos, Size
from fhomm.ui.button import DynamicIcon, AnimatedIcon


class State(fhomm.ui.state_tuple(['monster_id'], submodule='view_army')):
    @property
    def monster(self):
        return MONSTERS[self.monster_id]

    @staticmethod
    def next_monster(s):
        return s._replace(monster_id=((s.monster_id + 1) % len(MONSTERS)))

    @staticmethod
    def prev_monster(s):
        return s._replace(monster_id=((s.monster_id - 1) % len(MONSTERS)))


class WalkingMonsterIcon(DynamicIcon):

    FRAMES = 6

    def __init__(self, imgs, **kwargs):
        def select_img(state, ext_state):
            return imgs[
                ext_state.monster_id * WalkingMonsterIcon.FRAMES +
                (state.ticks // AnimatedIcon.TICKS_PER_FRAME) % WalkingMonsterIcon.FRAMES
            ]

        w = max(i.size.w for i in imgs)
        h = max(i.size.h for i in imgs)
        super().__init__(Size(w, h), select_img, counts_ticks=True, **kwargs)
    

class ViewArmyWindow(fhomm.ui.Window):

    CMD_NEXT_MONSTER = fhomm.command.cmd_update(State.next_monster)
    CMD_PREV_MONSTER = fhomm.command.cmd_update(State.prev_monster)

    def __init__(self, toolkit, monster):

        all_monster_imgs = [
            toolkit.load_sprite(icn, idx)
            for icn in [self.icn_name(m.icn_name) for m in MONSTERS]
            for idx in range(0, 6)
        ]
        min_off_x = min(img.offset.x for img in all_monster_imgs)
        min_off_y = min(img.offset.y for img in all_monster_imgs)
        off = Pos(-min_off_x, -min_off_y)
        print(f"off: {off}")

        imgs = [
            img.moved_by(off)
            for img in all_monster_imgs
        ]

        children = [
            fhomm.ui.Window.Slot(
                WalkingMonsterIcon(imgs),
                Pos(0, 0),
                'ani_monster_walk',
                '_self',
            ),
        ]

        super().__init__(
            toolkit.load_sprite('viewarmy.icn'),
            children,
            border_width=37,    # TODO: may need separate w/h here
            state=State(monster_id=monster.id),
        )

    @staticmethod
    def icn_name(monster_icn_name):
        if monster_icn_name in WIP_ICN_MONSTERS:
            return f'{monster_icn_name}.wip'

        else:
            return f'{monster_icn_name}.wlk'

    def on_key_up(self, key):
        if key == pygame.K_ESCAPE:
            return fhomm.command.CMD_CLOSE

    def on_key_down(self, key):
        if key == pygame.K_RIGHT:
            return self.CMD_NEXT_MONSTER

        elif key == pygame.K_LEFT:
            return self.CMD_PREV_MONSTER

    def on_key_hold(self, key):
        return self.on_key_down(key)
