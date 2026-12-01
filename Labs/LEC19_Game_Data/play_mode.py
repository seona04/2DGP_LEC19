import pickle

from pico2d import *
import game_world
import game_framework
import common


def handle_events():
    event_list = get_events()
    for event in event_list:
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            game_framework.quit()
        elif event.type == SDL_KEYDOWN and event.key == SDLK_s:
            save_world()
        # fill here
        else:
            common.boy.handle_event(event)


def save_world():
    with open(game_world.SAVE_FILE, 'wb') as save_file:
        pickle.dump(game_world.world, save_file, pickle.HIGHEST_PROTOCOL)


def init():
    pass


def pause():
    common.boy.pause()


def resume():
    pass


def finish():
    game_world.clear()
    common.boy = None


def update():
    game_world.update()
    game_world.handle_collisions()  # 모든 객체를 움직인 다음 충돌을 검사한다.


def render():
    clear_canvas()
    game_world.render()
    update_canvas()
