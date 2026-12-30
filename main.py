import pygame
import random
import time
import os
import json
import requests
import re
import math
import webbrowser

# === PATH & INIT ===
PATH = os.path.abspath('.') + '/'

pygame.init()
pygame.mixer.init()
pygame.font.init()

# === SCREEN ===
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SCALED)
clock = pygame.time.Clock()
fps_font = pygame.font.SysFont(None, 30)

# === COLORS ===
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# === GLOBAL STATE FLAGS ===
entering_name = False
game_active = False
viewing_high_score = False
choosing_mode = False
choosing_difficulty = False
viewing_rules = False

# === GAME CONSTANTS ===
game_duration = 60  # seconds
MAX_BALLS = 2

# === FONTS ===
font = pygame.font.Font(PATH + "nrkis.ttf", 100)
button_font = pygame.font.Font(PATH + "nrkis.ttf", 72)
points_font = pygame.font.Font(PATH + "OzradCLM.otf", 100)
input_font = pygame.font.Font(PATH + "nrkis.ttf", 50)
large_font = pygame.font.Font(PATH + "nrkis.ttf", 60)
player_name_font = pygame.font.Font(PATH + "nrkis.ttf", 30)
player_name_font_2 = pygame.font.Font(PATH + "nrkis.ttf", 34)
MAX_CARD_NAME_WIDTH = 250

# === IMAGES ===
card_image = pygame.transform.scale(pygame.image.load(PATH + 'Card.png'), (294, 408))
tutorial_button_image = pygame.transform.scale(
    pygame.image.load(PATH + 'tutorial_button.png'), (348, 123)
)

mode1_image = pygame.transform.scale(pygame.image.load(PATH + 'mode1.png'), (400, 400))
mode2_image = pygame.transform.scale(pygame.image.load(PATH + 'mode2.png'), (400, 400))

background_images = {
    'mode1': pygame.transform.scale(
        pygame.image.load(PATH + 'background1.png'), (SCREEN_WIDTH, SCREEN_HEIGHT)
    ),
    'mode2': pygame.transform.scale(
        pygame.image.load(PATH + 'background2.png'), (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
}

home_background = pygame.transform.scale(
    pygame.image.load(PATH + 'home_background.png'), (SCREEN_WIDTH, SCREEN_HEIGHT)
)
rules_image = pygame.transform.scale(
    pygame.image.load(PATH + 'rules.png'), (SCREEN_WIDTH, SCREEN_HEIGHT)
)
mode_selection_background = pygame.transform.scale(
    pygame.image.load(PATH + 'mode_selection_background.png'), (SCREEN_WIDTH, SCREEN_HEIGHT)
)
difficulty_selection_background = pygame.transform.scale(
    pygame.image.load(PATH + 'difficulty_selection_background.png'), (SCREEN_WIDTH, SCREEN_HEIGHT)
)

mute_image = pygame.transform.scale(pygame.image.load(PATH + 'mute.png'), (308, 93))
unmute_image = pygame.transform.scale(pygame.image.load(PATH + 'unmute.png'), (308, 93))

name_input_background = pygame.transform.scale(
    pygame.image.load(PATH + 'name_input_background.png').convert_alpha(),
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

high_score_background = pygame.transform.scale(
    pygame.image.load(PATH + 'high_score_background.png'),
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

# === SOUNDS ===
sounds = {
    RED: pygame.mixer.Sound(PATH + 'sounds/red_sound.wav'),
    GREEN: pygame.mixer.Sound(PATH + 'sounds/green_sound.wav'),
    BLUE: pygame.mixer.Sound(PATH + 'sounds/blue_sound.wav'),
    YELLOW: pygame.mixer.Sound(PATH + 'sounds/yellow_sound.wav'),
    'error': pygame.mixer.Sound(PATH + 'sounds/error_sound.wav'),
}
Click = pygame.mixer.Sound(PATH + 'sounds/click.wav')

muted = False


def play_sound(sound, muted_flag):
    if not muted_flag:
        pygame.mixer.stop()
        sound.play()


def play_background_music():
    if not muted and not pygame.mixer.music.get_busy():
        pygame.mixer.music.load(PATH + 'background_music.mp3')
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)


def stop_background_music():
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()


# === UTILS ===
def display_fps():
    fps = str(int(clock.get_fps()))
    fps_text = fps_font.render(fps, True, pygame.Color('white'))
    screen.blit(fps_text, (10, 10))


def clean_player_name(name: str) -> str:
    # Remove (something), digits, underscores, and trim
    name = re.sub(r'\(.*?\)', '', name)
    name = re.sub(r'\d', '', name)
    name = name.replace('_', ' ')
    name = name.strip()
    return name


def display_player_name(player_name: str):
    cleaned_name = clean_player_name(player_name)
    name_text = player_name_font.render(cleaned_name, True, pygame.Color('white'))
    screen.blit(name_text, (1160, 0))


def display_highscore(high_score):
    high_score_text = player_name_font.render(f"{high_score}", True, pygame.Color('white'))
    screen.blit(high_score_text, (1190, 37))


def load_images_from_folder(folder):
    images = {}
    for filename in os.listdir(folder):
        if filename.endswith(".png"):
            img = pygame.image.load(os.path.join(folder, filename)).convert_alpha()
            images[filename.split('.')[0]] = img
    return images


character_images = load_images_from_folder(PATH + 'images/ISRAELILEAUGE')

corner_images = {
    RED: pygame.transform.scale(
        pygame.image.load(PATH + 'corner_red.png').convert_alpha(), (329, 297)
    ),
    BLUE: pygame.transform.scale(
        pygame.image.load(PATH + 'corner_blue.png').convert_alpha(), (379, 339)
    ),
    YELLOW: pygame.transform.scale(
        pygame.image.load(PATH + 'corner_yellow.png').convert_alpha(), (297, 325)
    ),
    GREEN: pygame.transform.scale(
        pygame.image.load(PATH + 'corner_green.png').convert_alpha(), (327, 295)
    )
}

CORNER_SIZE = 310
corners = {
    "top_left": (0, 0, CORNER_SIZE, CORNER_SIZE, RED),
    "top_right": ((SCREEN_WIDTH - CORNER_SIZE) + 15, 0, CORNER_SIZE, CORNER_SIZE, YELLOW),
    "bottom_left": (0, (SCREEN_HEIGHT - CORNER_SIZE) - 25, CORNER_SIZE, CORNER_SIZE, BLUE),
    "bottom_right": (
        (SCREEN_WIDTH - CORNER_SIZE) - 16,
        (SCREEN_HEIGHT - CORNER_SIZE) + 13,
        CORNER_SIZE,
        CORNER_SIZE,
        GREEN
    ),
}

# === NAME MAPPING & COLOR MAP ===
# Maps player names to image files
name_mapping = {
    "Eugen Trica.png": 'image_1.png',
    "Avi Binyamin.png": 'image_2.png',
    "Avishay Cohen.png": 'image_3.png',
    "Avraham Beit Halevi.png": 'image_4.png',
    "Eduardo Guerrero.png": 'image_5.png',
    "Edwin Gyasi.png": 'image_6.png',
    "Adi Gotlieb.png": 'image_7.png',
    "Aharon Amar.png": 'image_8.png',
    "Ubong Moses Ekpai.png": 'image_9.png',
    "Oscar Gloukh.png": 'image_10.png',
    "Ofek Bitton.png": 'image_11.png',
    "Or Inbrum.png": 'image_12.png',
    "Uri Uzan.png": 'image_13.png',
    "Osher Davida.png": 'image_14.png',
    "Oshri Gita.png": 'image_15.png',
    "Iyad Abu Abaid.png": 'image_16.png',
    "Ibezito Ogbonna.png": 'image_17.png',
    "Ibrahima Bangoura.png": 'image_18.png',
    "Ivan Getsko.png": 'image_19.png',
    "Eyal Ben Ami.png": 'image_20.png',
    "Eyal Berkovic.png": 'image_21.png',
    "Eyal Golasa.png": 'image_22.png',
    "Itzik Cohen.png": 'image_23.png',
    "Eitan Tibi.png": 'image_24.png',
    "Alon Harazi.png": 'image_25.png',
    "Eli Ohana.png": 'image_26.png',
    "Eli Dasa.png": 'image_27.png',
    "Eli Cohen.png": 'image_28.png',
    "Elyaniv Barda.png": 'image_29.png',
    "Alisson dos Santos.png": 'image_30.png',
    "Eliran Danin.png": 'image_31.png',
    "Eliran Hudeda.png": 'image_32.png',
    "Oleksandr Uvarov.png": 'image_33.png',
    "Aleksandar Boljevic.png": 'image_34.png',
    "Alen Ozbolt.png": 'image_35.png',
    "Andres Tunez.png": 'image_36.png',
    "Anthony Annan.png": 'image_37.png',
    "Assi Domb.png": 'image_38.png',
    "Apoula Edel.png": 'image_39.png',
    "Aaron Olanare.png": 'image_40.png',
    "Arik Benado.png": 'image_41.png',
    "Boni Ginzburg.png": 'image_42.png',
    "Beram Kayal.png": 'image_43.png',
    "Ben Bitton.png": 'image_44.png',
    "Baruch Dego.png": 'image_45.png',
    "Barak Badash.png": 'image_46.png',
    "Barak Yitzhaki.png": 'image_47.png',
    "Barak Levi.png": 'image_48.png',
    "Junior Viza.png": 'image_49.png',
    "Jonathan Assous.png": 'image_50.png',
    "Dorde Jovanovic.png": 'image_51.png',
    "Gadi Brumer.png": 'image_52.png',
    "Godsway Donyoh.png": 'image_53.png',
    "Gai Assulin.png": 'image_54.png',
    "Guy Badash.png": 'image_55.png',
    "Guy Haimov.png": 'image_56.png',
    "Giora Antman.png": 'image_57.png',
    "Gil Itzhak.png": 'image_58.png',
    "Gili Vermouth.png": 'image_59.png',
    "Gal Alberman.png": 'image_60.png',
    "Douglas da Silva.png": 'image_61.png',
    "Dedi Ben Dayan.png": 'image_62.png',
    "David Amsalem.png": 'image_63.png',
    "Avram Grant.png": 'image_64.png',
    "Dudu Aouate.png": 'image_65.png',
    "Dudu Biton.png": 'image_66.png',
    "Dudu Dahan.png": 'image_67.png',
    "Dor Elo.png": 'image_68.png',
    "Dor Hugi.png": 'image_69.png',
    "Dor Kochav.png": 'image_70.png',
    "Diogo Verdasca.png": 'image_71.png',
    "Dino Ndlovu.png": 'image_72.png',
    "Dan Einbinder.png": 'image_73.png',
    "Dan Biton.png": 'image_74.png',
    "Danny Amos.png": 'image_75.png',
    "Deni Hocko.png": 'image_76.png',
    "Daniel Brailovsky.png": 'image_77.png',
    "Daniel de Ridder.png": 'image_78.png',
    "Daniel Haber.png": 'image_79.png',
    "Daniel Peretz.png": 'image_80.png',
    "Daniel Peretz (2000).png": 'image_81.png',
    "Danil Lesovoy.png": 'image_82.png',
    "Danilo Asprilla.png": 'image_83.png',
    "Derek Boateng.png": 'image_84.png',
    "Vincent Enyeama.png": 'image_85.png',
    "Johan Audel.png": 'image_86.png',
    "Jorginho.png": 'image_87.png',
    "Zeev Haimovich.png": 'image_88.png',
    "Haim Megrelishvili.png": 'image_89.png',
    "Hasan Abu Zaid.png": 'image_90.png',
    "Hasan Bedjaev.png": 'image_91.png',
    "Tal Ben Haim (1982).png": 'image_92.png',
    "Tal Ben Haim (1989).png": 'image_93.png',
    "Yoav Gerafi.png": 'image_94.png',
    "Yoav Ziv.png": 'image_95.png',
    "Yochanan Vollach.png": 'image_96.png',
    "Yonatan Cohen.png": 'image_97.png',
    "Yossi Abukasis.png": 'image_98.png',
    "Joris van Overeem.png": 'image_99.png',
    "Yaniv Brik.png": 'image_100.png',
    "Yaakov Assayag.png": 'image_101.png',
    "Yero Bello.png": 'image_102.png',
    "Jaroslav Bako.png": 'image_103.png',
    "Kfir Edri.png": 'image_104.png',
    "Kfir Udi.png": 'image_105.png',
    "Cristian Alvarez.png": 'image_106.png',
    "Luis Hernandez Rodriguez.png": 'image_107.png',
    "Lior Asulin.png": 'image_108.png',
    "Liviu Antal.png": 'image_109.png',
    "Levi Garcia.png": 'image_110.png',
    "Maor Buzaglo.png": 'image_111.png',
    "Marc Valiente.png": 'image_112.png',
    "Moanes Dabour.png": 'image_113.png',
    "Mohammad Abu Fani.png": 'image_114.png',
    "Mohammad Ghadir.png": 'image_115.png',
    "Mohammad Kalibat.png": 'image_116.png',
    "Moti Ivanir.png": 'image_117.png',
    "Moti Barshazki.png": 'image_118.png',
    "Mikhail Osinov.png": 'image_119.png',
    "Michael Zandberg.png": 'image_120.png',
    "Mikael Alphonse.png": 'image_121.png',
    "Miko Bello.png": 'image_122.png',
    "Meni Basson.png": 'image_123.png',
    "Maxim Grechkin.png": 'image_124.png',
    "Marlon de Jesus.png": 'image_125.png',
    "Marko Jankovic.png": 'image_126.png',
    "Moshe Ben Lulu.png": 'image_127.png',
    "Matan Ohayon.png": 'image_128.png',
    "Neta Lavi.png": 'image_129.png',
    "Niv Zrihan.png": 'image_130.png',
    "Nir Davidovich.png": 'image_131.png',
    "Steve Gohouri.png": 'image_132.png',
    "Stefanos Athanasiadis.png": 'image_133.png',
    "Ayid Habshi.png": 'image_134.png',
    "Eden Ben Basat.png": 'image_135.png',
    "Oded Baloush.png": 'image_136.png',
    "Omer Atzili.png": 'image_137.png',
    "Omer Buchsenbaum.png": 'image_138.png',
    "Omer Damari.png": 'image_139.png',
    "Omri Glazer.png": 'image_140.png',
    "Ofer Talker.png": 'image_141.png',
    "Idan Vered.png": 'image_142.png',
    "Idan Tal.png": 'image_143.png',
    "Amit Bitton.png": 'image_144.png',
    "Omri Afek.png": 'image_145.png',
    "Eran Levy.png": 'image_146.png',
    "Pablo Brandan.png": 'image_147.png',
    "Patrick Twumasi.png": 'image_148.png',
    "Plamen Galabov.png": 'image_149.png',
    "Chico Ofoedu.png": 'image_150.png',
    "Zvi Ehrlich.png": 'image_151.png',
    "Kais Ghanem.png": 'image_152.png',
    "Kamil Vacek.png": 'image_153.png',
    "Carlos Garcia.png": 'image_154.png',
    "Ravid Gazal.png": 'image_155.png',
    "Radovan Hromadko.png": 'image_156.png',
    "Rudy Haddad.png": 'image_157.png',
    "Ronaldo Vasquez.png": 'image_158.png',
    "Roni Levy.png": 'image_159.png',
    "Roi Gordana.png": 'image_160.png',
    "Raz Meir.png": 'image_161.png',
    "Richmond Boakye.png": 'image_162.png',
    "Rami Abu Laban.png": 'image_163.png',
    "Ran Abukarat.png": 'image_164.png',
    "Ran Binyamin.png": 'image_165.png',
    "Rafi Osmo.png": 'image_166.png',
    "Xavier Anderson.png": 'image_167.png',
    "Shavit Elimelech.png": 'image_168.png',
    "Shuli Gilardi.png": 'image_169.png',
    "Sean Goldberg.png": 'image_170.png',
    "Shon Weissman.png": 'image_171.png',
    "Shahar Hirsh.png": 'image_172.png',
    "Shay Elias.png": 'image_173.png',
    "Shay Holtzman.png": 'image_174.png',
    "Shalom Avitan.png": 'image_175.png',
    "Shlomi Azulay.png": 'image_176.png',
    "Shlomi Arbeitman.png": 'image_177.png',
    "Shimon Gershon.png": 'image_178.png',
    "Sheran Yeini.png": 'image_179.png',
    "Tom Almadon.png": 'image_180.png'
}

character_color_map = {
    "Eugen Trica": [(BLUE, 100)],
    "Avi Binyamin": [(RED, 100)],
    "Avishay Cohen": [(YELLOW, 100), (BLUE, 14)],
    "Avraham Beit Halevi": [(RED, 100), (BLUE, 9)],
    "Eduardo Guerrero": [(YELLOW, 100)],
    "Edwin Gyasi": [(YELLOW, 100)],
    "Adi Gotlieb": [(RED, 100), (YELLOW, 22)],
    "Aharon Amar": [(GREEN, 100)],
    "Ubong Moses Ekpai": [(GREEN, 100)],
    "Oscar Gloukh": [(BLUE, 100)],
    "Ofek Bitton": [(RED, 100)],
    "Or Inbrum": [(YELLOW, 100), (RED, 100)],
    "Uri Uzan": [(GREEN, 100), (RED, 66), (YELLOW, 33), (BLUE, 33)],
    "Osher Davida": [(RED, 100), (BLUE, 25)],
    "Oshri Gita": [(GREEN, 100)],
    "Iyad Abu Abaid": [(RED, 100), (GREEN, 40)],
    "Ibezito Ogbonna": [(RED, 100)],
    "Ibrahima Bangoura": [(YELLOW, 100)],
    "Ivan Getsko": [(GREEN, 100)],
    "Eyal Berkovic": [(GREEN, 100), (BLUE, 25)],
    "Eyal Golasa": [(BLUE, 100), (GREEN, 77)],
    "Itzik Cohen": [(GREEN, 100)],
    "Eitan Tibi": [(BLUE, 100), (YELLOW, 50)],
    "Alon Harazi": [(YELLOW, 100), (GREEN, 10)],
    "Eli Ohana": [(YELLOW, 100)],
    "Eli Dasa": [(YELLOW, 100), (BLUE, 83)],
    "Eli Cohen": [(GREEN, 100), (YELLOW, 37)],
    "Elyaniv Barda": [(GREEN, 100), (RED, 100)],
    "Alisson dos Santos": [(GREEN, 100)],
    "Eliran Danin": [(YELLOW, 100), (GREEN, 25), (RED, 25)],
    "Eliran Hudeda": [(YELLOW, 100)],
    "Oleksandr Uvarov": [(BLUE, 100)],
    "Aleksandar Boljevic": [(RED, 100)],
    "Alen Ozbolt": [(RED, 100)],
    "Andres Tunez": [(YELLOW, 100)],
    "Anthony Annan": [(YELLOW, 100)],
    "Assi Domb": [(RED, 100), (YELLOW, 33)],
    "Apoula Edel": [(RED, 100)],
    "Aaron Olanare": [(YELLOW, 100)],
    "Arik Benado": [(GREEN, 100), (YELLOW, 44)],
    "Boni Ginzburg": [(BLUE, 100), (GREEN, 75), (YELLOW, 25)],
    "Beram Kayal": [(GREEN, 100)],
    "Ben Bitton": [(RED, 100), (BLUE, 20), (YELLOW, 20)],
    "Baruch Dego": [(RED, 100), (BLUE, 33)],
    "Barak Badash": [(BLUE, 100), (RED, 50)],
    "Barak Yitzhaki": [(BLUE, 100), (YELLOW, 90)],
    "Barak Levi": [(BLUE, 100)],
    "Junior Viza": [(YELLOW, 100)],
    "Jonathan Assous": [(BLUE, 100)],
    "Dorde Jovanovic": [(BLUE, 100)],
    "Gadi Brumer": [(BLUE, 100)],
    "Godsway Donyoh": [(GREEN, 100)],
    "Gai Assulin": [(RED, 100)],
    "Guy Badash": [(RED, 100)],
    "Guy Haimov": [(BLUE, 100), (GREEN, 27)],
    "Giora Antman": [(YELLOW, 100), (RED, 75), (GREEN, 50)],
    "Gil Itzhak": [(GREEN, 100), (RED, 100)],
    "Gili Vermouth": [(RED, 100), (BLUE, 100), (GREEN, 50)],
    "Gal Alberman": [(BLUE, 100), (GREEN, 100), (YELLOW, 50)],
    "Douglas da Silva": [(RED, 100)],
    "Dedi Ben Dayan": [(BLUE, 100), (RED, 66)],
    "David Amsalem": [(YELLOW, 100), (RED, 33)],
    "Avram Grant": [(BLUE, 100)],
    "Dudu Aouate": [(GREEN, 100)],
    "Dudu Biton": [(RED, 100), (BLUE, 66), (GREEN, 33)],
    "Dudu Dahan": [(RED, 100)],
    "Dor Elo": [(RED, 100)],
    "Dor Hugi": [(GREEN, 100), (RED, 33)],
    "Dor Kochav": [(GREEN, 100)],
    "Diogo Verdasca": [(YELLOW, 100)],
    "Dino Ndlovu": [(GREEN, 100)],
    "Dan Einbinder": [(YELLOW, 100), (RED, 36), (BLUE, 27)],
    "Daniel Peretz": [(BLUE, 100)],
    "Dan Biton": [(BLUE, 100)],
    "Danny Amos": [(RED, 100)],
    "Deni Hocko": [(YELLOW, 100)],
    "Daniel Brailovsky": [(GREEN, 100)],
    "Daniel de Ridder": [(RED, 100)],
    "Daniel Haber": [(GREEN, 100)],
    "Daniel Peretz (2000)": [(BLUE, 100)],
    "Danil Lesovoy": [(GREEN, 100)],
    "Danilo Asprilla": [(YELLOW, 100)],
    "Derek Boateng": [(YELLOW, 100)],
    "Vincent Enyeama": [(RED, 100), (BLUE, 40)],
    "Johan Audel": [(YELLOW, 100)],
    "Jorginho": [(YELLOW, 100)],
    "Zeev Haimovich": [(RED, 100), (YELLOW, 66)],
    "Haim Megrelishvili": [(GREEN, 100), (YELLOW, 33), (BLUE, 16)],
    "Hasan Abu Zaid": [(BLUE, 100), (RED, 25)],
    "Hasan Bedjaev": [(RED, 100)],
    "Tal Ben Haim (1982)": [(BLUE, 100), (YELLOW, 57)],
    "Tal Ben Haim (1989)": [(BLUE, 100), (RED, 25)],
    "Yoav Gerafi": [(RED, 100)],
    "Yoav Ziv": [(BLUE, 100), (YELLOW, 71), (GREEN, 28)],
    "Yochanan Vollach": [(GREEN, 100)],
    "Yonatan Cohen": [(BLUE, 100)],
    "Yossi Abukasis": [(RED, 100), (YELLOW, 43)],
    "Joris van Overeem": [(BLUE, 100)],
    "Yaniv Brik": [(GREEN, 100)],
    "Yaakov Assayag": [(YELLOW, 100)],
    "Yero Bello": [(GREEN, 100)],
    "Jaroslav Bako": [(RED, 100)],
    "Kfir Edri": [(BLUE, 100), (YELLOW, 50), (RED, 50)],
    "Kfir Udi": [(RED, 100)],
    "Cristian Alvarez": [(YELLOW, 100)],
    "Luis Hernandez Rodriguez": [(BLUE, 100)],
    "Lior Asulin": [(YELLOW, 100), (RED, 66)],
    "Liviu Antal": [(RED, 100), (YELLOW, 33)],
    "Levi Garcia": [(YELLOW, 100)],
    "Maor Buzaglo": [(GREEN, 100), (BLUE, 66), (YELLOW, 33), (RED, 33)],
    "Marc Valiente": [(GREEN, 100)],
    "Moanes Dabour": [(BLUE, 100)],
    "Mohammad Abu Fani": [(GREEN, 100)],
    "Mohammad Ghadir": [(GREEN, 100)],
    "Mohammad Kalibat": [(GREEN, 100)],
    "Moti Ivanir": [(BLUE, 100), (RED, 14)],
    "Moti Barshazki": [(RED, 100)],
    "Mikhail Osinov": [(BLUE, 100)],
    "Michael Zandberg": [(GREEN, 100), (YELLOW, 80), (RED, 40)],
    "Mikael Alphonse": [(GREEN, 100)],
    "Miko Bello": [(BLUE, 100)],
    "Meni Basson": [(BLUE, 100)],
    "Maxim Grechkin": [(YELLOW, 100)],
    "Marlon de Jesus": [(GREEN, 100)],
    "Marko Jankovic": [(YELLOW, 100), (RED, 100)],
    "Moshe Ben Lulu": [(YELLOW, 100)],
    "Matan Ohayon": [(GREEN, 100), (RED, 100)],
    "Neta Lavi": [(GREEN, 100)],
    "Niv Zrihan": [(YELLOW, 100), (RED, 100)],
    "Nir Davidovich": [(GREEN, 100)],
    "Steve Gohouri": [(BLUE, 100)],
    "Stefanos Athanasiadis": [(GREEN, 100)],
    "Ayid Habshi": [(GREEN, 100)],
    "Eden Ben Basat": [(GREEN, 100), (BLUE, 66), (RED, 16)],
    "Oded Baloush": [(GREEN, 100)],
    "Omer Atzili": [(YELLOW, 100), (BLUE, 100), (GREEN, 75)],
    "Omer Buchsenbaum": [(GREEN, 100)],
    "Omer Damari": [(RED, 100), (GREEN, 50)],
    "Omri Glazer": [(GREEN, 100)],
    "Ofer Talker": [(YELLOW, 100)],
    "Idan Vered": [(YELLOW, 100), (GREEN, 60), (RED, 30)],
    "Idan Tal": [(YELLOW, 100), (GREEN, 80), (RED, 20)],
    "Amit Bitton": [(RED, 100)],
    "Omri Afek": [(RED, 100), (YELLOW, 60), (GREEN, 60)],
    "Eran Levy": [(GREEN, 100), (YELLOW, 100), (BLUE, 25)],
    "Pablo Brandan": [(YELLOW, 100)],
    "Patrick Twumasi": [(YELLOW, 100)],
    "Plamen Galabov": [(YELLOW, 100)],
    "Chico Ofoedu": [(BLUE, 100)],
    "Zvi Ehrlich": [(RED, 100)],
    "Kais Ghanem": [(RED, 100)],
    "Kamil Vacek": [(GREEN, 100)],
    "Carlos Garcia": [(BLUE, 100)],
    "Ravid Gazal": [(GREEN, 100), (BLUE, 50)],
    "Radovan Hromadko": [(GREEN, 100)],
    "Ronaldo Vasquez": [(RED, 100)],
    "Roni Levy": [(GREEN, 100), (YELLOW, 100)],
    "Roi Gordana": [(RED, 100)],
    "Raz Meir": [(GREEN, 100), (RED, 10)],
    "Richmond Boakye": [(YELLOW, 100)],
    "Rami Abu Laban": [(RED, 100)],
    "Ran Abukarat": [(GREEN, 100)],
    "Ran Binyamin": [(RED, 100)],
    "Rafi Osmo": [(GREEN, 100)],
    "Xavier Anderson": [(GREEN, 100)],
    "Shavit Elimelech": [(RED, 100), (BLUE, 38)],
    "Shuli Gilardi": [(RED, 100)],
    "Sean Goldberg": [(BLUE, 100), (YELLOW, 40), (RED, 20), (GREEN, 20)],
    "Shon Weissman": [(GREEN, 100)],
    "Shahar Hirsh": [(RED, 100), (GREEN, 66)],
    "Shay Elias": [(RED, 100)],
    "Shay Holtzman": [(GREEN, 100), (YELLOW, 100)],
    "Shalom Avitan": [(YELLOW, 100), (RED, 66)],
    "Shlomi Azulay": [(GREEN, 100), (BLUE, 42), (RED, 42), (YELLOW, 28)],
    "Shlomi Arbeitman": [(GREEN, 100), (YELLOW, 33), (RED, 16)],
    "Shimon Gershon": [(RED, 100), (YELLOW, 45)],
    "Sheran Yeini": [(BLUE, 100)],
    "Tom Almadon": [(GREEN, 100), (RED, 40)],
}


# === CLASSES ===
class VirtualKeyboard:
    def __init__(self, screen_surf):
        self.screen = screen_surf
        self.keys = [
            'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P',
            'A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', '-',
            'Z', 'X', 'C', 'V', 'B', 'N', 'M', '.', "'",
            '<-', 'SPACE'
        ]
        self.key_size = (80, 80)
        self.margin = 21
        self.font = pygame.font.Font(PATH + "nrkis.ttf", 40)
        self.key_rects = []
        self.create_keys()

    def create_keys(self):
        self.key_rects = []
        row = -0.5
        col = 0
        total_width = 10 * (self.key_size[0] + self.margin) - self.margin
        start_x = (SCREEN_WIDTH - total_width) // 2

        for key in self.keys:
            if key == 'SPACE':
                x = start_x
                y = SCREEN_HEIGHT - (3 - row) * (self.key_size[1] + self.margin) - self.margin
                self.key_rects.append(
                    (pygame.Rect(x, y, total_width, self.key_size[1]), key)
                )
                col += 10
            else:
                x = start_x + col * (self.key_size[0] + self.margin)
                y = SCREEN_HEIGHT - (3 - row) * (self.key_size[1] + self.margin) - self.margin
                self.key_rects.append(
                    (pygame.Rect(x, y, self.key_size[0], self.key_size[1]), key)
                )
                col += 1

            if col > 9:
                col = 0
                row += 1

    def draw(self):
        for rect, key in self.key_rects:
            pygame.draw.rect(self.screen, (40, 40, 40), rect)
            pygame.draw.rect(self.screen, WHITE, rect, 2)
            label = self.font.render(key, True, WHITE)
            label_rect = label.get_rect(center=rect.center)
            self.screen.blit(label, label_rect)

    def get_key_at_pos(self, pos):
        for rect, key in self.key_rects:
            if rect.collidepoint(pos):
                if key in ('<-', 'BACKSPACE'):
                    return 'BACKSPACE'
                if key == 'SPACE':
                    return 'SPACE'
                return key
        return None


class Ball:
    def __init__(self, color, character_images_dict, card_img):
        self.color = color
        self.character = random.choice(list(character_images_dict.keys()))
        self.original_image = character_images_dict[self.character]
        self.image = pygame.transform.scale(self.original_image, (361, 246))
        self.card_image = card_img
        self.rect = self.image.get_rect()
        self.radius = self.rect.width // 2
        self.x = random.randint(self.radius, SCREEN_WIDTH - self.radius)
        self.y = SCREEN_HEIGHT - self.radius
        self.dy = get_initial_velocity()
        self.gravity = 0.8
        self.dragging = False

        self.original_character_name = None
        for player_file, image_file in name_mapping.items():
            if image_file.split('.')[0] == self.character:
                self.original_character_name = player_file.replace(".png", "")
                break

        if self.original_character_name is None:
            print(f"Warning: Original character name not found for {self.character}")
        else:
            if self.original_character_name not in character_color_map:
                print(f"Warning: Character {self.original_character_name} not found in character_color_map")
            else:
                possible_colors = [c for c, _ in character_color_map[self.original_character_name]]
                if self.color not in possible_colors:
                    print(
                        f"Warning: Character {self.original_character_name} color "
                        f"{self.color} does not match any color in character_color_map"
                    )

    def draw(self, screen_surf):
        card_rect = self.card_image.get_rect(center=(self.x, self.y))
        screen_surf.blit(self.card_image, card_rect)

        screen_surf.blit(
            self.image,
            (self.x - self.image.get_width() // 2,
             self.y - self.image.get_height() // 2 - 10)
        )

        cleaned_name = clean_player_name(self.original_character_name or self.character)
        player_name_text = player_name_font_2.render(cleaned_name, True, WHITE)
        if player_name_text.get_width() > MAX_CARD_NAME_WIDTH:
            ratio = MAX_CARD_NAME_WIDTH / player_name_text.get_width()
            player_name_text = pygame.transform.smoothscale(
                player_name_text,
                (MAX_CARD_NAME_WIDTH, int(player_name_text.get_height() * ratio))
            )
        name_text_rect = player_name_text.get_rect(
            center=(self.x, self.y + card_rect.height // 2 - 58)
        )
        screen_surf.blit(player_name_text, name_text_rect)

    def move(self):
        if not self.dragging:
            self.y += self.dy
            self.dy += self.gravity

    def has_fallen_off_screen(self):
        return self.y - self.radius > SCREEN_HEIGHT

    def snap_to_corner(self):
        MARGIN = 50
        snapped = False
        for _, (x1, y1, width, height, color) in corners.items():
            corner_center_x = x1 + width // 2
            corner_center_y = y1 + height // 2
            distance = math.hypot(self.x - corner_center_x, self.y - corner_center_y)
            if distance <= MARGIN and self.color == color:
                self.x = corner_center_x
                self.y = corner_center_y
                snapped = True
                break
        if not snapped:
            self.x = random.randint(self.radius, SCREEN_WIDTH - self.radius)
            self.y = random.randint(self.radius, SCREEN_HEIGHT - self.radius)

    def is_in_correct_corner(self):
        MARGIN = 50
        for _, (x1, y1, width, height, color) in corners.items():
            corner_center_x = x1 + width // 2
            corner_center_y = y1 + height // 2
            distance = math.hypot(self.x - corner_center_x, self.y - corner_center_y)
            if distance <= MARGIN and self.color == color:
                return True
        return False


# === HELPERS FOR BALLS ===
def get_initial_velocity():
    if selected_difficulty == 'easy':
        return -29
    elif selected_difficulty == 'hard':
        return -19
    elif selected_difficulty == 'impossible':
        return -14
    return -10


def create_new_ball(color, character_images_dict, card_img):
    ball = Ball(color, character_images_dict, card_img)
    ball.x = random.randint(ball.radius, SCREEN_WIDTH - ball.radius)
    ball.y = random.randint(ball.radius, SCREEN_HEIGHT - ball.radius)
    if selected_difficulty == 'impossible':
        ball.gravity = 0.5
    return ball


def create_parallel_balls(num_balls, color, character_images_dict, card_img):
    return [create_new_ball(color, character_images_dict, card_img) for _ in range(num_balls)]


def draw_corners(ball_obj):
    if ball_obj.dragging:
        for _, (x1, y1, width, height, color) in corners.items():
            if x1 <= ball_obj.x <= x1 + width and y1 <= ball_obj.y <= y1 + height:
                screen.blit(corner_images[color], (x1, y1))


# === HIGH SCORES (GIST) ===
HIGH_SCORES_EASY_URL = 'https://api.github.com/gists/...'
HIGH_SCORES_HARD_URL = 'https://api.github.com/gists/...'
HIGH_SCORES_IMPOSSIBLE_URL = 'https://api.github.com/gists/...'

GITHUB_T_Example = 'Github_Token_Here'
headers = {
    'Authorization': f'token {GITHUB_T_Example}',
    'Accept': 'application/vnd.github.v3+json'
}


def download_json(gist_url):
    response = requests.get(gist_url, headers=headers)
    response.raise_for_status()
    gist_data = response.json()
    file_content = next(iter(gist_data['files'].values()))['content']
    return json.loads(file_content)


def upload_json(gist_url, data):
    response = requests.get(gist_url, headers=headers)
    response.raise_for_status()
    gist_data = response.json()
    file_name = next(iter(gist_data['files'].keys()))
    update_data = {
        "files": {
            file_name: {
                "content": json.dumps(data, indent=4)
            }
        }
    }
    response = requests.patch(gist_url, headers=headers, data=json.dumps(update_data))
    response.raise_for_status()
    return response.json()


def update_high_score(high_scores_list, new_score_entry):
    updated = False
    for score_entry in high_scores_list:
        if score_entry['name'] == new_score_entry['name']:
            if new_score_entry['score'] > score_entry['score']:
                score_entry['score'] = new_score_entry['score']
            updated = True
            break

    if not updated:
        high_scores_list.append(new_score_entry)

    high_scores_list = sorted(high_scores_list, key=lambda x: x['score'], reverse=True)[:10]
    for index, score_entry in enumerate(high_scores_list):
        score_entry['rank'] = index + 1
    return high_scores_list


def display_high_score_rank(high_scores_list, player_high_score):
    sorted_high_scores = sorted(high_scores_list, key=lambda x: x['score'], reverse=True)
    player_rank = None
    for index, entry in enumerate(sorted_high_scores):
        if entry['score'] == player_high_score:
            player_rank = index + 1
            break

    if player_rank is not None:
        rank_text = large_font.render(f"Your Rank: {player_rank}", True, WHITE)
    else:
        rank_text = large_font.render("Your Rank: N/A", True, WHITE)

    screen.blit(rank_text, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))


def load_high_scores():
    global high_scores_easy, high_scores_hard, high_scores_impossible
    try:
        high_scores_easy = download_json(HIGH_SCORES_EASY_URL)
    except Exception as e:
        print(f"Error loading high scores (easy): {e}")
        high_scores_easy = []

    try:
        high_scores_hard = download_json(HIGH_SCORES_HARD_URL)
    except Exception as e:
        print(f"Error loading high scores (hard): {e}")
        high_scores_hard = []

    try:
        high_scores_impossible = download_json(HIGH_SCORES_IMPOSSIBLE_URL)
    except Exception as e:
        print(f"Error loading high scores (impossible): {e}")
        high_scores_impossible = []


def save_high_scores():
    try:
        upload_json(HIGH_SCORES_EASY_URL, high_scores_easy)
    except Exception as e:
        print(f"Error saving high scores (easy): {e}")

    try:
        upload_json(HIGH_SCORES_HARD_URL, high_scores_hard)
    except Exception as e:
        print(f"Error saving high scores (hard): {e}")

    try:
        upload_json(HIGH_SCORES_IMPOSSIBLE_URL, high_scores_impossible)
    except Exception as e:
        print(f"Error saving high scores (impossible): {e}")


# === PLAYER DATA ===
PLAYER_DATA_FILE = 'player_data.json'


def load_player_data():
    if os.path.exists(PLAYER_DATA_FILE):
        with open(PLAYER_DATA_FILE, 'r', encoding='utf-8') as file:
            return json.load(file)
    return {'name': '', 'high_score': 0}


def save_player_data(data):
    with open(PLAYER_DATA_FILE, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False)


def update_player_high_score(new_score):
    if new_score > player_data['high_score']:
        player_data['high_score'] = new_score
        save_player_data(player_data)


# === INITIAL HIGH SCORES & PLAYER ===
high_scores_easy = []
high_scores_hard = []
high_scores_impossible = []
load_high_scores()

player_data = load_player_data()

# === UI RECTS ===
start_button_text = button_font.render("                             ", True, WHITE)
start_button_rect = start_button_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 200))

high_score_button_text = button_font.render("         ", True, WHITE)
high_score_button_rect = high_score_button_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

rules_button_text = button_font.render("       ", True, WHITE)
rules_button_rect = rules_button_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 200))

mute_button_rect = mute_image.get_rect(center=(SCREEN_WIDTH - 165, SCREEN_HEIGHT - 70))

mode1_button_rect = mode1_image.get_rect(center=(SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2))
mode2_button_rect = mode2_image.get_rect(center=(SCREEN_WIDTH // 2 + 250, SCREEN_HEIGHT // 2))

easy_button_rect = pygame.Rect((SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 - 120), (350, 100))
hard_button_rect = pygame.Rect((SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 + 20), (350, 100))
impossible_button_rect = pygame.Rect((SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 + 160), (350, 100))

back_button_rect = pygame.Rect(550, 620, 150, 50).inflate(100, 20)
back_button_text = button_font.render("      ", True, WHITE)

tutorial_button_rect = tutorial_button_image.get_rect(center=(SCREEN_WIDTH // 2 - 450, SCREEN_HEIGHT // 2 + 293))

save_button_rect = pygame.Rect((SCREEN_WIDTH // 2 - 700, SCREEN_HEIGHT // 2 - 300), (400, 300))
continue_button_rect = pygame.Rect((SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 210), (400, 60))
input_rect = pygame.Rect((SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 120), (400, 100))

high_score_easy_button_rect = pygame.Rect((5, 150), (200, 60))
high_score_hard_button_rect = pygame.Rect((5, 230), (200, 60))
high_score_impossible_button_rect = pygame.Rect((5, 310), (200, 60))

high_scores_easy_text = large_font.render("      ", True, WHITE)
high_scores_hard_text = large_font.render("      ", True, WHITE)
high_scores_impossible_text = large_font.render("       ", True, WHITE)

# === GAME STATE VARS ===
selected_mode = None
selected_difficulty = None
background_image = None

score = 0
points_change = 0
points_change_time = 0
high_score_display = 'easy'

balls = []
dragging_ball = None
next_ball_time = 0

input_active = False
input_text = ""
saved = False

key_repeat_delay = 300
key_repeat_interval = 50

virtual_keyboard = VirtualKeyboard(screen)

pygame.key.set_repeat(key_repeat_delay, key_repeat_interval)

if player_data['name'] == '':
    entering_name = True

running = True
start_time = 0

# === MAIN LOOP ===
play_background_music()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # ===== MAIN MENU MOUSE =====
        elif (event.type == pygame.MOUSEBUTTONDOWN and
              not game_active and
              not viewing_high_score and
              not choosing_mode and
              not viewing_rules and
              not entering_name and
              not choosing_difficulty):

            mouse_x, mouse_y = event.pos
            play_sound(Click, muted)

            if start_button_rect.collidepoint(mouse_x, mouse_y):
                choosing_mode = True
            elif high_score_button_rect.collidepoint(mouse_x, mouse_y):
                viewing_high_score = True
            elif rules_button_rect.collidepoint(mouse_x, mouse_y):
                viewing_rules = True
            elif mute_button_rect.collidepoint(mouse_x, mouse_y):
                muted = not muted
                if muted:
                    stop_background_music()
                else:
                    play_background_music()

        # ===== ESC FROM GAME =====
        elif game_active and event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            game_active = False

        # ===== VIEW HIGH SCORE EVENTS =====
        elif event.type == pygame.MOUSEBUTTONDOWN and viewing_high_score:
            play_sound(Click, muted)
            mouse_x, mouse_y = event.pos
            if high_score_easy_button_rect.collidepoint(mouse_x, mouse_y):
                high_score_display = 'easy'
            elif high_score_hard_button_rect.collidepoint(mouse_x, mouse_y):
                high_score_display = 'hard'
            elif high_score_impossible_button_rect.collidepoint(mouse_x, mouse_y):
                high_score_display = 'impossible'
            else:
                viewing_high_score = False

        elif event.type == pygame.KEYDOWN and viewing_high_score:
            # Press any key to exit
            viewing_high_score = False

        # ===== VIEW RULES =====
        elif event.type == pygame.MOUSEBUTTONDOWN and viewing_rules:
            play_sound(Click, muted)
            viewing_rules = False

        # ===== MODE SELECTION =====
        elif event.type == pygame.MOUSEBUTTONDOWN and choosing_mode:
            play_sound(Click, muted)
            mouse_x, mouse_y = event.pos
            if mode1_button_rect.collidepoint(mouse_x, mouse_y):
                choosing_difficulty = True
                choosing_mode = False
                selected_mode = 'mode1'
            elif mode2_button_rect.collidepoint(mouse_x, mouse_y):
                # Mode 2 has no logic yet
                pass

        # ===== DIFFICULTY SELECTION =====
        elif event.type == pygame.MOUSEBUTTONDOWN and choosing_difficulty:
            play_sound(Click, muted)
            mouse_x, mouse_y = event.pos

            if easy_button_rect.collidepoint(mouse_x, mouse_y):
                selected_difficulty = 'easy'
                background_image = background_images['mode1']
                game_active = True
                choosing_difficulty = False
                start_time = time.time()
                score = 0
                balls = [create_new_ball(RED, character_images, card_image)]

            elif hard_button_rect.collidepoint(mouse_x, mouse_y):
                selected_difficulty = 'hard'
                background_image = background_images['mode1']
                game_active = True
                choosing_difficulty = False
                start_time = time.time()
                score = 0
                balls = [create_new_ball(RED, character_images, card_image)]

            elif impossible_button_rect.collidepoint(mouse_x, mouse_y):
                selected_difficulty = 'impossible'
                background_image = background_images['mode1']
                game_active = True
                choosing_difficulty = False
                start_time = time.time()
                score = 0
                balls = create_parallel_balls(1, RED, character_images, card_image)
                next_ball_time = time.time() + random.uniform(2, 5)

            elif tutorial_button_rect.collidepoint(mouse_x, mouse_y):
                webbrowser.open("https://www.youtube.com/watch?v=rEm6cCNRX3Q")

        # ===== GAME EVENTS (DRAGGING BALLS) =====
        if game_active:
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = event.pos
                if back_button_rect.collidepoint(mouse_x, mouse_y):
                    game_active = False
                else:
                    if selected_difficulty == 'impossible':
                        ball = balls[0]
                        card_rect = ball.card_image.get_rect(center=(ball.x, ball.y))
                        if card_rect.collidepoint(event.pos):
                            ball.dragging = True
                            offset_x = ball.x - mouse_x
                            offset_y = ball.y - mouse_y
                            dragging_ball = ball
                    else:
                        for ball in balls:
                            card_rect = ball.card_image.get_rect(center=(ball.x, ball.y))
                            if card_rect.collidepoint(event.pos):
                                ball.dragging = True
                                offset_x = ball.x - mouse_x
                                offset_y = ball.y - mouse_y

            elif event.type == pygame.MOUSEBUTTONUP:
                for ball in balls[:]:
                    if ball.dragging:
                        mouse_x, mouse_y = event.pos
                        ball.x = mouse_x + offset_x
                        ball.y = mouse_y + offset_y

                        correct = False
                        if ball.original_character_name in character_color_map:
                            for color, points in character_color_map[ball.original_character_name]:
                                in_correct_corner = any(
                                    True
                                    for _, (x1, y1, width, height, c) in corners.items()
                                    if x1 <= ball.x <= x1 + width
                                    and y1 <= ball.y <= y1 + height
                                    and c == color
                                )
                                if in_correct_corner:
                                    score += points
                                    points_change = points
                                    points_change_time = time.time()
                                    play_sound(sounds[color], muted)
                                    ball.snap_to_corner()
                                    correct = True
                                    break

                        if not correct:
                            score -= 50
                            points_change = -50
                            points_change_time = time.time()
                            play_sound(sounds['error'], muted)

                        if not ball.has_fallen_off_screen():
                            balls.remove(ball)
                            balls.append(
                                create_new_ball(
                                    random.choice([RED, BLUE, YELLOW, GREEN]),
                                    character_images,
                                    card_image
                                )
                            )

                        ball.dragging = False
                        dragging_ball = None

            elif event.type == pygame.MOUSEMOTION:
                mouse_x, mouse_y = event.pos
                for ball in balls:
                    if ball.dragging:
                        ball.x = mouse_x + offset_x
                        ball.y = mouse_y + offset_y

        # ===== ENTER NAME EVENTS =====
        if entering_name:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if input_text.strip():
                        player_data['name'] = input_text
                        save_player_data(player_data)
                        entering_name = False
                        input_text = ""
                        saved = False
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    if event.unicode:
                        input_text += event.unicode

            elif event.type == pygame.MOUSEBUTTONDOWN:
                play_sound(Click, muted)
                mouse_x, mouse_y = event.pos

                if save_button_rect.collidepoint(mouse_x, mouse_y) and not saved:
                    if input_text.strip():
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
                        saved = True

                elif continue_button_rect.collidepoint(mouse_x, mouse_y):
                    entering_name = False
                    input_text = ""
                    saved = False

                else:
                    key = virtual_keyboard.get_key_at_pos(event.pos)
                    if key:
                        if key == 'BACKSPACE':
                            input_text = input_text[:-1]
                        elif key == 'SPACE':
                            input_text = input_text + ' '
                        else:
                            input_text += key

    # ===== PER-FRAME LOGIC =====
    # Background music plays outside of gameplay
    if game_active:
        stop_background_music()
    else:
        play_background_music()

    # ===== DRAWING =====
    if game_active:
        elapsed_time = time.time() - start_time
        remaining_time = game_duration - elapsed_time

        if remaining_time <= 0:
            game_active = False
            entering_name = player_data['name'] == ''

            if not entering_name:
                new_score_entry = {'name': player_data['name'], 'score': score}
                if selected_difficulty == 'easy':
                    high_scores_easy = update_high_score(high_scores_easy, new_score_entry)
                elif selected_difficulty == 'hard':
                    high_scores_hard = update_high_score(high_scores_hard, new_score_entry)
                elif selected_difficulty == 'impossible':
                    high_scores_impossible = update_high_score(high_scores_impossible, new_score_entry)

                save_high_scores()
                update_player_high_score(score)

        screen.blit(background_image, (0, 0))

        for ball in balls:
            ball.move()
            ball.draw(screen)
            if ball.dragging:
                draw_corners(ball)

        if selected_difficulty == 'impossible' and len(balls) < MAX_BALLS and time.time() > next_ball_time:
            balls.append(
                create_new_ball(
                    random.choice([RED, BLUE, YELLOW, GREEN]),
                    character_images,
                    card_image
                )
            )
            next_ball_time = time.time() + random.uniform(2, 5)

        for ball in balls[:]:
            if ball.has_fallen_off_screen():
                score -= 50
                points_change = -50
                points_change_time = time.time()
                play_sound(sounds['error'], muted)
                balls.remove(ball)
                balls.append(
                    create_new_ball(
                        random.choice([RED, BLUE, YELLOW, GREEN]),
                        character_images,
                        card_image
                    )
                )

        small_font = pygame.font.Font(PATH + 'OzradCLM.otf', 40)
        score_text = small_font.render(f"  : {score}", True, WHITE)
        timer_val = int(max(0, remaining_time))
        timer_text = small_font.render(f"    : {timer_val}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        timer_rect = timer_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(score_text, score_rect)
        screen.blit(timer_text, timer_rect)

        if time.time() - points_change_time < 1:
            points_change_text = points_font.render(f"{points_change}", True, WHITE)
            points_change_rect = points_change_text.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            )
            screen.blit(points_change_text, points_change_rect)

        screen.blit(back_button_text, back_button_rect)
        display_player_name(player_data['name'])

    elif entering_name:
        screen.blit(name_input_background, (0, 0))

        input_text_surface = input_font.render(input_text, True, WHITE)
        input_text_rect = input_text_surface.get_rect(center=input_rect.center)
        screen.blit(input_text_surface, input_text_rect)

        save_button_text = button_font.render("        ", True, BLACK)
        save_button_text_rect = save_button_text.get_rect(center=save_button_rect.center)
        screen.blit(save_button_text, save_button_text_rect)

        continue_button_text = button_font.render("                 ", True, BLACK)
        continue_button_text_rect = continue_button_text.get_rect(center=continue_button_rect.center)
        screen.blit(continue_button_text, continue_button_text_rect)

        virtual_keyboard.draw()

    elif viewing_high_score:
        screen.blit(high_score_background, (0, 0))
        screen.blit(high_scores_easy_text, high_score_easy_button_rect)
        screen.blit(high_scores_hard_text, high_score_hard_button_rect)
        screen.blit(high_scores_impossible_text, high_score_impossible_button_rect)

        if high_score_display == 'easy':
            scores_to_display = high_scores_easy
            display_high_score_rank(high_scores_easy, player_data['high_score'])
        elif high_score_display == 'hard':
            scores_to_display = high_scores_hard
            display_high_score_rank(high_scores_hard, player_data['high_score'])
        else:
            scores_to_display = high_scores_impossible
            display_high_score_rank(high_scores_impossible, player_data['high_score'])

        high_score_text = large_font.render(f" ({high_score_display.capitalize()})", True, WHITE)
        screen.blit(
            high_score_text,
            (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, 50)
        )

        y_offset = 140
        top_scores = scores_to_display[:5]
        for index, entry in enumerate(top_scores):
            text_color = BLACK if index in [3, 4] else WHITE
            name_text = large_font.render(entry['name'], True, text_color)
            score_text = large_font.render(f"{entry['score']}", True, text_color)
            name_x = SCREEN_WIDTH // 2 - 370
            score_x = SCREEN_WIDTH - score_text.get_width() - 250
            screen.blit(name_text, (name_x, y_offset))
            screen.blit(score_text, (score_x, y_offset))
            y_offset += 120

        continue_text = large_font.render("Press any key to continue", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
        screen.blit(continue_text, continue_rect)

    elif choosing_mode:
        screen.blit(mode_selection_background, (0, 0))
        screen.blit(mode1_image, mode1_button_rect)
        screen.blit(mode2_image, mode2_button_rect)

    elif choosing_difficulty:
        screen.blit(difficulty_selection_background, (0, 0))
        screen.blit(tutorial_button_image, tutorial_button_rect)

    elif viewing_rules:
        screen.blit(rules_image, (0, 0))
        continue_text = button_font.render("            ", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
        screen.blit(continue_text, continue_rect)

    else:
        screen.blit(home_background, (0, 0))
        screen.blit(start_button_text, start_button_rect)
        screen.blit(high_score_button_text, high_score_button_rect)
        screen.blit(rules_button_text, rules_button_rect)
        screen.blit(unmute_image if not muted else mute_image, mute_button_rect)

        display_player_name(player_data['name'])
        display_highscore(player_data['high_score'])

    display_fps()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
