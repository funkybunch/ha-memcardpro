"""Isolate package modules from Home Assistant's integration loader."""

from pathlib import Path
import sys
from types import ModuleType

INTEGRATION_PACKAGE = Path(__file__).parents[1] / "custom_components" / "memcardpro"

package = ModuleType("custom_components.memcardpro")
package.__path__ = [str(INTEGRATION_PACKAGE)]
sys.modules["custom_components.memcardpro"] = package
