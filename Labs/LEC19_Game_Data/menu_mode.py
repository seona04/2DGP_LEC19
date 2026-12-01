import os
import pickle
import tomllib

from pico2d import *
import game_framework
import game_world
import common
import play_mode

from ground import Ground
from boy import Boy
from ball import Ball
from zombie import Zombie

menu = None


def init():
    global menu
    menu = load_image('menu.png')


def finish():
    global menu
    menu = None


def pause():
    pass


def resume():
    pass


# [N] 새 게임: 게임 월드를 새로 만든다.
def create_new_world():
    game_world.add_object(Ground(), 0)

    # 운동장에 흩어져 있는 공 30개 (소년/좀비보다 먼저 추가해서 그들 아래에 그려지도록 한다)
    balls = [Ball() for _ in range(30)]
    game_world.add_objects(balls)

    common.boy = Boy()
    game_world.add_object(common.boy)
    game_world.add_collision_pair('boy:ball', common.boy, None)

    with open('zombie_data.toml', 'rb') as data_file:
        zombie_data = tomllib.load(data_file)
    zombies = [Zombie(**data) for data in zombie_data['zombies']]
    game_world.add_objects(zombies)

    for zombie in zombies:
        game_world.add_collision_pair('zombie:ball', zombie, None)

    for ball in balls:
        game_world.add_collision_pair('boy:ball', None, ball)
        game_world.add_collision_pair('zombie:ball', None, ball)


def load_saved_world():
    with open(game_world.SAVE_FILE, 'rb') as save_file:
        loaded_world = pickle.load(save_file)

    if (not isinstance(loaded_world, list)
            or len(loaded_world) != len(game_world.world)
            or not all(isinstance(layer, list) for layer in loaded_world)):
        raise ValueError('Saved game world has an invalid layer structure')

    objects = [obj for layer in loaded_world for obj in layer]
    boy = next((obj for obj in objects if isinstance(obj, Boy)), None)
    if boy is None:
        raise ValueError('Saved game world does not contain a boy')

    game_world.world[:] = loaded_world
    game_world.collision_pairs.clear()
    common.boy = boy

    balls = [obj for obj in objects if isinstance(obj, Ball)]
    zombies = [obj for obj in objects if isinstance(obj, Zombie)]
    Zombie.count = max(Zombie.count, len(zombies))

    game_world.add_collision_pair('boy:ball', boy, None)
    for zombie in zombies:
        game_world.add_collision_pair('zombie:ball', zombie, None)
    for ball in balls:
        game_world.add_collision_pair('boy:ball', None, ball)
        game_world.add_collision_pair('zombie:ball', None, ball)


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_n:
            print('Create New World!')
            create_new_world()
            game_framework.change_mode(play_mode)
            return  # 모드를 바꿨으므로 남은 이벤트는 처리하지 않는다.
        elif event.type == SDL_KEYDOWN and event.key == SDLK_l:
            print('Load Saved World!')
            load_saved_world()
            game_framework.change_mode(play_mode)
            return


def update():
    pass


def render():
    clear_canvas()
    menu.draw(get_canvas_width() // 2, get_canvas_height() // 2)
    update_canvas()
