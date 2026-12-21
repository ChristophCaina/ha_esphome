from pathlib import PurePosixPath

import esphome.codegen as cg
from esphome.components import audio, media_source
import esphome.config_validation as cv
from esphome.const import CONF_FILES, CONF_ID, CONF_PATH
from esphome.types import ConfigType

DEPENDENCIES = ["esp32", "psram"]
AUTO_LOAD = ["audio"]

CONF_BASE_PATH = "base_path"
CONF_NAME_ID = "id"

sd_audio_ns = cg.esphome_ns.namespace("sd_audio")
SdAudioMediaSource = sd_audio_ns.class_("SdAudioMediaSource", cg.Component, media_source.MediaSource)

# File extension -> (C++ type, codec request)
_TYPES = {
    ".mp3": ("MP3", audio.request_mp3_support),
    ".flac": ("FLAC", audio.request_flac_support),
    ".wav": ("WAV", audio.request_wav_support),
    ".opus": ("OPUS", audio.request_opus_support),
}


def _validate_path(value: str) -> str:
    value = cv.string_strict(value)
    if not value.startswith("/"):
        raise cv.Invalid("path must start with / (relative to base_path)")
    if PurePosixPath(value).suffix.lower() not in _TYPES:
        raise cv.Invalid(f"unsupported file type, use one of {', '.join(_TYPES)}")
    return value


FILE_SCHEMA = cv.Schema(
    {
        cv.Required(CONF_NAME_ID): cv.All(cv.string_strict, cv.Length(min=1, max=31)),
        cv.Required(CONF_PATH): _validate_path,
    }
)


def _request_codecs(config: ConfigType) -> ConfigType:
    audio.request_micro_decoder_support()
    for entry in config[CONF_FILES]:
        _TYPES[PurePosixPath(entry[CONF_PATH]).suffix.lower()][1]()
    names = [entry[CONF_NAME_ID] for entry in config[CONF_FILES]]
    if len(names) != len(set(names)):
        raise cv.Invalid("file ids must be unique")
    return config


CONFIG_SCHEMA = cv.All(
    media_source.media_source_schema(SdAudioMediaSource)
    .extend(
        {
            cv.Optional(CONF_BASE_PATH, default="/sdcard"): cv.string_strict,
            cv.Required(CONF_FILES): cv.All(cv.ensure_list(FILE_SCHEMA), cv.Length(min=1, max=16)),
        }
    )
    .extend(cv.COMPONENT_SCHEMA),
    cv.only_on_esp32,
    _request_codecs,
)


async def to_code(config: ConfigType) -> None:
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await media_source.register_media_source(var, config)
    base = config[CONF_BASE_PATH].rstrip("/")
    cg.add_define("SD_AUDIO_MAX_FILES", len(config[CONF_FILES]))
    for entry in config[CONF_FILES]:
        path = entry[CONF_PATH]
        file_type = _TYPES[PurePosixPath(path).suffix.lower()][0]
        cg.add(
            var.add_file(
                entry[CONF_NAME_ID],
                base + path,
                cg.RawExpression(f"micro_decoder::AudioFileType::{file_type}"),
            )
        )
