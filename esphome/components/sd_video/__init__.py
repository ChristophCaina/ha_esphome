"""Plays MJPEG videos from the SD card on an LVGL object (ESP32-P4 hardware JPEG decoder)."""

from esphome import automation
import esphome.codegen as cg
from esphome.components.esp32 import get_esp32_variant
from esphome.components.esp32.const import VARIANT_ESP32P4
from esphome.components.lvgl.types import lv_obj_t
import esphome.config_validation as cv
from esphome.const import CONF_ID
from esphome.types import ConfigType

DOMAIN = "sd_video"
DEPENDENCIES = ["esp32", "lvgl"]

CONF_CONTAINER = "container"
CONF_FULLSCREEN_CONTAINER = "fullscreen_container"
CONF_BASE_PATH = "base_path"
CONF_FPS = "fps"
CONF_MAX_WIDTH = "max_width"
CONF_MAX_HEIGHT = "max_height"
CONF_MAX_FRAME_SIZE = "max_frame_size"
CONF_RGB_ORDER = "rgb_order"
CONF_ON_START = "on_start"
CONF_ON_END = "on_end"
CONF_FILE = "file"
CONF_REPEAT = "repeat"

sd_video_ns = cg.esphome_ns.namespace("sd_video")
SdVideo = sd_video_ns.class_("SdVideo", cg.Component)
PlayAction = sd_video_ns.class_("PlayAction", automation.Action, cg.Parented.template(SdVideo))
StopAction = sd_video_ns.class_("StopAction", automation.Action, cg.Parented.template(SdVideo))
IsPlayingCondition = sd_video_ns.class_(
    "IsPlayingCondition", automation.Condition, cg.Parented.template(SdVideo)
)


def _only_p4(config: ConfigType) -> ConfigType:
    if get_esp32_variant() != VARIANT_ESP32P4:
        raise cv.Invalid("sd_video needs the hardware JPEG decoder of the ESP32-P4")
    return config


CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(SdVideo),
            cv.Required(CONF_CONTAINER): cv.use_id(lv_obj_t),
            cv.Optional(CONF_FULLSCREEN_CONTAINER): cv.use_id(lv_obj_t),
            cv.Optional(CONF_BASE_PATH, default="/sdcard"): cv.string,
            cv.Optional(CONF_FPS, default=15): cv.int_range(min=1, max=30),
            cv.Optional(CONF_MAX_WIDTH, default=1024): cv.int_range(min=16, max=1920),
            cv.Optional(CONF_MAX_HEIGHT, default=600): cv.int_range(min=16, max=1088),
            cv.Optional(CONF_MAX_FRAME_SIZE, default=256 * 1024): cv.int_range(
                min=16 * 1024, max=2 * 1024 * 1024
            ),
            cv.Optional(CONF_RGB_ORDER, default="BGR"): cv.one_of("BGR", "RGB", upper=True),
            cv.Optional(CONF_ON_START): automation.validate_automation({}),
            cv.Optional(CONF_ON_END): automation.validate_automation({}),
        }
    ).extend(cv.COMPONENT_SCHEMA),
    _only_p4,
)


async def to_code(config: ConfigType) -> None:
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    container = await cg.get_variable(config[CONF_CONTAINER])
    cg.add(var.set_container(cg.RawExpression(f"&{container}")))
    if (full_id := config.get(CONF_FULLSCREEN_CONTAINER)) is not None:
        full = await cg.get_variable(full_id)
        cg.add(var.set_fullscreen_container(cg.RawExpression(f"&{full}")))
    cg.add(var.set_base_path(config[CONF_BASE_PATH]))
    cg.add(var.set_fps(config[CONF_FPS]))
    cg.add(var.set_max_size(config[CONF_MAX_WIDTH], config[CONF_MAX_HEIGHT]))
    cg.add(var.set_max_frame_size(config[CONF_MAX_FRAME_SIZE]))
    cg.add(var.set_rgb_order_rgb(config[CONF_RGB_ORDER] == "RGB"))
    for conf in config.get(CONF_ON_START, []):
        await automation.build_callback_automation(var, "add_on_start_callback", [], conf)
    for conf in config.get(CONF_ON_END, []):
        await automation.build_callback_automation(var, "add_on_end_callback", [], conf)


VIDEO_ID_SCHEMA = cv.Schema({cv.GenerateID(): cv.use_id(SdVideo)})


@automation.register_action(
    "sd_video.play",
    PlayAction,
    VIDEO_ID_SCHEMA.extend(
        {
            cv.Required(CONF_FILE): cv.templatable(cv.string),
            cv.Optional(CONF_REPEAT, default=False): cv.templatable(cv.boolean),
        }
    ),
    synchronous=True,
)
async def play_to_code(config, action_id, template_arg, args):
    var = cg.new_Pvariable(action_id, template_arg)
    await cg.register_parented(var, config[CONF_ID])
    cg.add(var.set_file(await cg.templatable(config[CONF_FILE], args, cg.std_string)))
    cg.add(var.set_repeat(await cg.templatable(config[CONF_REPEAT], args, cg.bool_)))
    return var


@automation.register_action(
    "sd_video.stop",
    StopAction,
    automation.maybe_simple_id(VIDEO_ID_SCHEMA),
    synchronous=True,
)
async def stop_to_code(config, action_id, template_arg, args):
    var = cg.new_Pvariable(action_id, template_arg)
    await cg.register_parented(var, config[CONF_ID])
    return var


@automation.register_condition(
    "sd_video.is_playing",
    IsPlayingCondition,
    automation.maybe_simple_id(VIDEO_ID_SCHEMA),
)
async def is_playing_to_code(config, condition_id, template_arg, args):
    var = cg.new_Pvariable(condition_id, template_arg)
    await cg.register_parented(var, config[CONF_ID])
    return var
