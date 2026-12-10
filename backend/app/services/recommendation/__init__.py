from app.services.recommendation.engine import engine
from app.services.recommendation.headphone_strategy import HeadphoneStrategy
from app.services.recommendation.keyboard_strategy import KeyboardStrategy
from app.services.recommendation.laptop_strategy import LaptopStrategy
from app.services.recommendation.monitor_strategy import MonitorStrategy
from app.services.recommendation.mouse_strategy import MouseStrategy
from app.services.recommendation.pc_strategy import PCStrategy
from app.services.recommendation.smartphone_strategy import SmartphoneStrategy
from app.services.recommendation.speaker_strategy import SpeakerStrategy
from app.services.recommendation.tv_strategy import TVStrategy

engine.register(PCStrategy())
engine.register(SmartphoneStrategy())
engine.register(MonitorStrategy())
engine.register(HeadphoneStrategy())
engine.register(SpeakerStrategy())
engine.register(TVStrategy())
engine.register(LaptopStrategy())
engine.register(KeyboardStrategy())
engine.register(MouseStrategy())

__all__ = ["engine"]
