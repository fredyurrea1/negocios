# python_pipeline_compat.py
from pathlib import Path
import sys

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from importlib import util

module_path = THIS_DIR / "03_train_score.py"
spec        = util.spec_from_file_location("train_score_module", module_path)
module      = util.module_from_spec(spec)
spec.loader.exec_module(module)

evaluate        = module.evaluate
fit_models      = module.fit_models
lift_table      = module.lift_table
model_frame     = module.model_frame
score_callcenter = module.score_callcenter
select_features = module.select_features
