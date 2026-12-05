# swarmsim public API: signatures only

Generated mechanically for the independent QA agent. Bodies and docstrings are left out on purpose, so expected values must come from the specifications. Constants are listed by name only.

## swarmsim.streams

```text
constant BLAS_THREAD_VARS
constant STREAM_TABLE
constant STREAM_TABLE_VERSION
class StreamError(Exception)
class StreamFactory
    def __init__(self, master_seed: 'int') -> 'None'
    def generator(self, name: 'str', robot: 'int | None' = None) -> 'np.random.Generator'
def blas_thread_report(environ: 'os._Environ | dict | None' = None) -> 'dict[str, str | None]'
def require_single_threaded_blas(environ: 'os._Environ | dict | None' = None) -> 'dict[str, str | None]'
def robot_seed(master_seed: 'int', robot: 'int') -> 'int'
def seed_sequence(master_seed: 'int', name: 'str', robot: 'int | None' = None) -> 'np.random.SeedSequence'
```

## swarmsim.config

```text
class Config
    def __init__(self, raw: 'Mapping[str, Any]') -> 'None'
    def group(self, prefix: 'str') -> 'dict[str, Any]'
    def load(cls, path: 'str | Path') -> "'Config'"
    def validate(self, required: 'Mapping[str, str]', known: 'Mapping[str, str] | None' = None) -> 'None'
    def view(self, prefixes: 'tuple[str, ...]') -> "'Config'"
class ConfigError(Exception)
    def __init__(self, errors: 'list[str]') -> 'None'
constant DERIVED
constant ENGINEERING
dataclass Entry(path: str, value: Any, source: str, procedure: str)
    def __init__(self, path: 'str', value: 'Any', source: 'str', procedure: 'str') -> None
constant FORBIDDEN_PARTITIONS
constant NOTATION_GROUPS
constant PURPOSES
constant SOURCE_CLASSES
def check_domain(value: 'Any', spec: 'str') -> 'str | None'
def derive(raw_values: 'Mapping[str, Any]') -> 'dict[str, float]'
def merge_required(*parts: 'Mapping[str, str]') -> 'dict[str, str]'
```

## swarmsim.maps

```text
constant ALLEY
constant BUILDING
constant MAP_FAMILY_SEED_RANGES
class MapError(Exception)
constant PARKING
dataclass PlacedObject(object_id: int, is_real: bool, cell: tuple[int, int], x: float, y: float, region: str, attributes: tuple[int, int])
    def __init__(self, object_id: 'int', is_real: 'bool', cell: 'tuple[int, int]', x: 'float', y: 'float', region: 'str', attributes: 'tuple[int, int]') -> None
constant REGION_NAMES
constant REQUIRED_ENTRIES
constant STREET
dataclass UrbanMap(family: str, index: int, cell_size: float, occupied: np.ndarray, region: np.ndarray, reachable: np.ndarray, depot: tuple[tuple[int, int], ...])
    def __init__(self, family: 'str', index: 'int', cell_size: 'float', occupied: 'np.ndarray', region: 'np.ndarray', reachable: 'np.ndarray', depot: 'tuple[tuple[int, int], ...]') -> None
    def cell_center(self, r: 'int', c: 'int') -> 'tuple[float, float]'
    def in_bounds(self, r: 'int', c: 'int') -> 'bool'
    def is_free(self, x: 'float', y: 'float') -> 'bool'
    property shape
    def to_cell(self, x: 'float', y: 'float') -> 'tuple[int, int]'
def generate_map(family: 'str', index: 'int', params: 'dict', n_robots: 'int') -> 'UrbanMap'
def map_seed(family: 'str', index: 'int') -> 'int'
def place_objects(m: 'UrbanMap', params: 'dict', rng: 'np.random.Generator') -> 'tuple[PlacedObject, ...]'
def with_objects(m: 'UrbanMap', objects: 'tuple[PlacedObject, ...]') -> 'UrbanMap'
```

## swarmsim.robot

```text
dataclass Command(v: float, omega: float)
    def __init__(self, v: 'float', omega: 'float') -> None
constant REQUIRED_ENTRIES
dataclass RobotState(robot_id: int, x: float, y: float, theta: float, battery: float, alive: bool, mobile: bool, range_ok: bool, camera_ok: bool, odometer: float, collisions: int)
    def __init__(self, robot_id: 'int', x: 'float', y: 'float', theta: 'float', battery: 'float', alive: 'bool' = True, mobile: 'bool' = True, range_ok: 'bool' = True, camera_ok: 'bool' = True, odometer: 'float' = 0.0, collisions: 'int' = 0) -> None
dataclass StateEstimate(robot_id: int, x: float, y: float, theta: float, battery: float, alive: bool, mobile: bool, range_ok: bool, camera_ok: bool)
    def __init__(self, robot_id: 'int', x: 'float', y: 'float', theta: 'float', battery: 'float', alive: 'bool', mobile: 'bool', range_ok: 'bool', camera_ok: 'bool') -> None
dataclass StepOutcome(state: RobotState, distance: float, energy: float, collided: bool)
    def __init__(self, state: 'RobotState', distance: 'float', energy: 'float', collided: 'bool') -> None
def estimate(s: 'RobotState', p: 'dict', rng: 'np.random.Generator') -> 'StateEstimate'
def integrate(x: 'float', y: 'float', theta: 'float', v: 'float', omega: 'float', dt: 'float') -> 'tuple[float, float, float]'
def move(s: 'RobotState', cmd: 'Command', m: 'UrbanMap', p: 'dict', dt: 'float') -> 'StepOutcome'
def wrap(a: 'float') -> 'float'
```

## swarmsim.sensors

```text
constant BISECTION_STEPS
constant RAY_STEP_CELLS
constant REQUIRED_ENTRIES
dataclass RangeScan(angles: np.ndarray, ranges: np.ndarray, hits: np.ndarray, true_ranges: np.ndarray)
    def __init__(self, angles: 'np.ndarray', ranges: 'np.ndarray', hits: 'np.ndarray', true_ranges: 'np.ndarray') -> None
def beam_angles(n: 'int', fov: 'float') -> 'np.ndarray'
def cast(m: 'UrbanMap', x: 'float', y: 'float', angles: 'np.ndarray', r_max: 'float') -> 'tuple[np.ndarray, np.ndarray]'
def line_of_sight(m: 'UrbanMap', x0: 'float', y0: 'float', x1: 'float', y1: 'float') -> 'bool'
def occluding_cells(m: 'UrbanMap', x0: 'float', y0: 'float', x1: 'float', y1: 'float') -> 'int'
def scan(m: 'UrbanMap', x: 'float', y: 'float', theta: 'float', p: 'dict', rng: 'np.random.Generator') -> 'RangeScan'
```

## swarmsim.perception

```text
dataclass Calibration(c_hat: float, ci: tuple[float, float], level: float, n: int)
    def __init__(self, c_hat: 'float', ci: 'tuple[float, float]', level: 'float', n: 'int') -> None
dataclass Detection(robot_id: int, t_obs: float, scores: tuple[float, ...], rel_range: float, rel_bearing: float, viewpoint_bin: tuple[int, int])
    def __init__(self, robot_id: 'int', t_obs: 'float', scores: 'tuple[float, ...]', rel_range: 'float', rel_bearing: 'float', viewpoint_bin: 'tuple[int, int]') -> None
dataclass GaussianStageModel(mu_real: np.ndarray, mu_decoy: np.ndarray, sigma: np.ndarray)
    def __init__(self, mu_real: 'np.ndarray', mu_decoy: 'np.ndarray', sigma: 'np.ndarray') -> None
    def from_params(cls, p: 'dict') -> "'GaussianStageModel'"
    def llr(self, scores: 'np.ndarray', c_llr: 'float' = 1.0, v: 'float' = 1.0) -> 'float'
    def llr_from_densities(self, scores: 'np.ndarray', v: 'float' = 1.0) -> 'float'
    def mean(self, is_real: 'bool', v: 'float' = 1.0) -> 'np.ndarray'
    def sample(self, is_real: 'bool', rng: 'np.random.Generator', v: 'float' = 1.0) -> 'np.ndarray'
constant REQUIRED_ENTRIES
constant STAGES
def detect(s: 'RobotState', objects: 'tuple[PlacedObject, ...]', m: 'UrbanMap', model: 'GaussianStageModel', p: 'dict', t: 'float', rng: 'np.random.Generator') -> 'tuple[list[Detection], list[int]]'
def fit_c_llr(llr: 'np.ndarray', is_real: 'np.ndarray', prior_logit: 'float' = 0.0, level: 'float' = 0.05, tol: 'float' = 1e-12, max_iter: 'int' = 100) -> 'Calibration'
def measure(r: 'float', b: 'float', p: 'dict', noise: 'np.ndarray') -> 'tuple[float, float]'
def view_quality(r: 'float', b: 'float', p: 'dict') -> 'float'
def viewpoint_bin(r_meas: 'float', b_meas: 'float', p: 'dict') -> 'tuple[int, int]'
```

## swarmsim.calibration

```text
dataclass BinnedStageModel(bins: Mapping[tuple[int, int], tuple[np.ndarray, np.ndarray, np.ndarray]])
    def __init__(self, bins: 'Mapping[tuple[int, int], tuple[np.ndarray, np.ndarray, np.ndarray]]') -> None
    def from_rows(cls, rows: 'Sequence[Sequence[float]]') -> "'BinnedStageModel'"
    def llr(self, scores: 'Sequence[float]', vbin: 'tuple[int, int]', c_llr: 'float') -> 'float'
    def to_rows(self, counts: 'Mapping[tuple[int, int], tuple[int, int]]') -> 'list[list[float]]'
dataclass Labelled(scores: np.ndarray, vbin: tuple[int, int], is_real: bool, v: float)
    def __init__(self, scores: 'np.ndarray', vbin: 'tuple[int, int]', is_real: 'bool', v: 'float') -> None
constant REQUIRED_ENTRIES
constant ROW
dataclass Reliability(edges: np.ndarray, mean_pred: np.ndarray, freq: np.ndarray, count: np.ndarray, statistic: float, dof: int, pvalue: float)
    def __init__(self, edges: 'np.ndarray', mean_pred: 'np.ndarray', freq: 'np.ndarray', count: 'np.ndarray', statistic: 'float', dof: 'int', pvalue: 'float') -> None
constant STAGES
def calibrate(model: 'GaussianStageModel', p_perc: 'Mapping', p_cal: 'Mapping') -> 'tuple[list[list[float]], float, float]'
def emulate(model: 'GaussianStageModel', p: 'Mapping', n: 'int', prior_real: 'float', seed: 'int') -> 'list[Labelled]'
def fit_binned(data: 'Sequence[Labelled]', n_min: 'int') -> 'tuple[BinnedStageModel, dict[tuple[int, int], tuple[int, int]]]'
def reliability(p_pred: 'np.ndarray', y: 'np.ndarray', n_bins: 'int' = 10) -> 'Reliability'
```

## swarmsim.messages

```text
constant CELL_FREE
constant CELL_OCCUPIED
constant CHANNELS
dataclass MapDelta(cells: tuple[int, ...], vals: tuple[int, ...], full: bool)
    def __init__(self, cells: 'tuple[int, ...]', vals: 'tuple[int, ...]', full: 'bool') -> None
    def from_wire(cls, d: 'dict[str, Any]') -> "'MapDelta'"
    def to_wire(self) -> 'dict[str, Any]'
class MessageError(Exception)
constant SCHEMAS
def check_payload(payload: 'Any') -> 'None'
def wire_size(payload: 'Any') -> 'int'
```

## swarmsim.channel

```text
constant BROADCAST
class Channel
    def __init__(self, params: 'dict', p_loss: 'float', dt: 'float', rng: 'np.random.Generator') -> 'None'
    def graph(self, robots: 'Sequence[RobotState]', faults: 'FaultState', t: 'float') -> 'set[tuple[int, int]]'
    def link(self, a: 'RobotState', b: 'RobotState', faults: 'FaultState', t: 'float') -> 'bool'
    def quality(self, a: 'RobotState', b: 'RobotState', m: 'UrbanMap', faults: 'FaultState', t: 'float') -> 'float'
    def transmit(self, msgs: 'Sequence[Message]', robots: 'Sequence[RobotState]', m: 'UrbanMap', faults: 'FaultState', t: 'float') -> 'list[Transmission]'
dataclass Message(sender: int, seq: int, dest: int, payload: Any, t_send: float)
    def __init__(self, sender: 'int', seq: 'int', dest: 'int', payload: 'Any', t_send: 'float') -> None
    property channel
    property msg_id
    property mtype
    property size
constant REQUIRED_ENTRIES
dataclass Transmission(msg: Message, receiver: int, channel_ok: bool, reason: str, t_arrival: float | None, q: float)
    def __init__(self, msg: 'Message', receiver: 'int', channel_ok: 'bool', reason: 'str', t_arrival: 'float | None', q: 'float') -> None
def components(n: 'int', edges: 'set[tuple[int, int]]') -> 'list[tuple[int, ...]]'
def distance_factor(d: 'float', comm_range: 'float', exponent: 'float') -> 'float'
```

## swarmsim.faults

```text
dataclass Fault(kind: str, t_start: float, t_end: float, robots: tuple[int, ...], groups: tuple[tuple[int, ...], ...], mode: str, sensor: str, extra_loss: float)
    def __init__(self, kind: 'str', t_start: 'float', t_end: 'float' = inf, robots: 'tuple[int, ...]' = (), groups: 'tuple[tuple[int, ...], ...]' = (), mode: 'str' = '', sensor: 'str' = '', extra_loss: 'float' = 0.0) -> None
    def active(self, t: 'float') -> 'bool'
class FaultError(Exception)
dataclass FaultState(faults: list[Fault])
    def __init__(self, faults: 'list[Fault]' = <factory>) -> None
    def active(self, t: 'float') -> 'list[Fault]'
    def add(self, f: 'Fault') -> 'None'
    def extra_loss(self, i: 'int', j: 'int', t: 'float') -> 'float'
    def separated(self, i: 'int', j: 'int', t: 'float') -> 'bool'
constant KINDS
def parse_fault(d: 'dict', n_robots: 'int') -> 'Fault'
def parse_schedule(items: 'list', n_robots: 'int') -> 'tuple[Fault, ...]'
def validate_fault(f: 'Fault', n_robots: 'int') -> 'Fault'
```

## swarmsim.events

```text
constant EVENT_TYPES
dataclass Event(time: float, robot: int, type_index: int, seq: int, payload: Any)
    def __init__(self, time: 'float', robot: 'int', type_index: 'int', seq: 'int', payload: 'Any') -> None
class EventQueue
    def __init__(self) -> 'None'
    def pop_until(self, time: 'float') -> 'list[Event]'
    def push(self, time: 'float', robot: 'int', kind: 'str', payload: 'Any') -> 'None'
```

## swarmsim.monitoring

```text
constant FIELD_REGISTRY
constant GT_SCHEMAS
class Monitor
    def __init__(self, header: 'Mapping[str, Any]') -> 'None'
    def digest(self) -> 'str'
    def log(self, robot: 'int', t: 'float', k: 'int', module: 'str', rtype: 'str', payload: 'Mapping[str, Any]') -> 'None'
    def log_ground_truth(self, robot: 'int', t: 'float', k: 'int', rtype: 'str', payload: 'Mapping[str, Any]') -> 'None'
    def records(self, rtype: 'str', ground_truth: 'bool' = False) -> 'list[dict[str, Any]]'
    def write(self, directory: 'str | Path') -> 'Path'
constant RECORD_SCHEMAS
constant SYSTEM
class SchemaError(Exception)
def canonical(obj: 'Any') -> 'str'
def environment_info(blas: 'Mapping[str, str | None]') -> 'dict[str, Any]'
def make_header(config_hash: 'str', seed: 'int', scenario_id: 'str', blas: 'Mapping[str, str | None]') -> 'dict[str, Any]'
def source_hash() -> 'str'
```

## swarmsim.simulator

```text
dataclass GroundTruthTap(records: list[tuple[int, str, dict[str, Any]]])
    def __init__(self, records: 'list[tuple[int, str, dict[str, Any]]]' = <factory>) -> None
    def add(self, robot_id: 'int', rtype: 'str', payload: 'dict[str, Any]') -> 'None'
constant ISIMULATOR_VERSION
dataclass MapGeometry(shape: tuple[int, int], cell_size: float)
    def __init__(self, shape: 'tuple[int, int]', cell_size: 'float') -> None
dataclass Observation(robot_id: int, t: float, k: int, estimate: StateEstimate, scan_angles: np.ndarray, scan_ranges: np.ndarray, scan_hits: np.ndarray, detections: tuple[Detection, ...])
    def __init__(self, robot_id: 'int', t: 'float', k: 'int', estimate: 'StateEstimate', scan_angles: 'np.ndarray', scan_ranges: 'np.ndarray', scan_hits: 'np.ndarray', detections: 'tuple[Detection, ...]') -> None
dataclass Outgoing(sender: int, dest: int, payload: Any)
    def __init__(self, sender: 'int', dest: 'int', payload: 'Any') -> None
constant POSG_COMPONENTS
constant POSG_NOT_IN_SIMULATOR
constant REQUIRED_ENTRIES
dataclass Scenario(family: str, index: int, faults: tuple[Fault, ...])
    def __init__(self, family: 'str', index: 'int', faults: 'tuple[Fault, ...]' = ()) -> None
    def from_dict(cls, d: 'Mapping[str, Any]', n_robots: 'int') -> "'Scenario'"
    property scenario_id
class Simulator
    def __init__(self, config: 'Config') -> 'None'
    property done
    property geometry
    def inject(self, fault: 'Fault') -> 'None'
    def reset(self, seed: 'int', scenario: 'Scenario') -> 'StepResult'
    property robot_ids
    def step(self, commands: 'Mapping[int, Command]', messages: 'Sequence[Outgoing]') -> 'StepResult'
class SimulatorError(Exception)
dataclass StepResult(t: float, k: int, observations: dict[int, Observation], deliveries: dict[int, list[Message]], tap: GroundTruthTap)
    def __init__(self, t: 'float', k: 'int', observations: 'dict[int, Observation]', deliveries: 'dict[int, list[Message]]', tap: 'GroundTruthTap') -> None
```

## swarmsim.baselines.b1

```text
dataclass B1Controller(robot_id: int, shape: tuple[int, int], cell_size: float, params: dict, robot_params: dict, p_stage: BinnedStageModel, a_sprt: float, c_llr: float, map: GridMap, hypotheses: list[Hypothesis], path: list[tuple[int, int]], last_share: float, last_full: float)
    def __init__(self, robot_id: 'int', shape: 'tuple[int, int]', cell_size: 'float', params: 'dict', robot_params: 'dict', p_stage: 'BinnedStageModel', a_sprt: 'float', c_llr: 'float', hypotheses: 'list[Hypothesis]' = <factory>, path: 'list[tuple[int, int]]' = <factory>, last_share: 'float' = -inf, last_full: 'float' = -inf) -> None
    def act(self, obs: 'Observation', delivered: 'list[Message]') -> 'tuple[Command, list[Outgoing], list[dict]]'
    def for_robot(cls, robot_id: 'int', geometry: 'MapGeometry', config) -> "'B1Controller'"
constant BROADCAST
constant CELL_FREE
constant CELL_OCCUPIED
constant FREE
class GridMap
    def __init__(self, shape: 'tuple[int, int]', cell_size: 'float', l_hit: 'float', l_miss: 'float', l_clamp: 'float') -> 'None'
    def delta(self) -> 'MapDelta'
    def frontier_path(self, start: 'tuple[int, int]') -> 'list[tuple[int, int]] | None'
    property grid
    def integrate_scan(self, x: 'float', y: 'float', theta: 'float', angles: 'np.ndarray', ranges: 'np.ndarray', hits: 'np.ndarray') -> 'None'
    def merge(self, delta: 'MapDelta', sender: 'int', seq: 'int') -> 'int'
    def own_state(self) -> 'np.ndarray'
    def snapshot(self) -> 'MapDelta'
dataclass Hypothesis(hyp: int, x: float, y: float, state: str, n_obs: int)
    def __init__(self, hyp: 'int', x: 'float', y: 'float', state: 'str' = 'Detected', n_obs: 'int' = 0) -> None
constant OCC
constant RAY_STEP_CELLS
constant REQUIRED_ENTRIES
constant UNKNOWN
```

## swarmsim.run

```text
dataclass EpisodeResult(digest: str, metrics: dict[str, Any], monitor: Monitor, v_sim: float, controllers: list)
    def __init__(self, digest: 'str', metrics: 'dict[str, Any]', monitor: 'Monitor', v_sim: 'float', controllers: 'list') -> None
constant KNOWN_ENTRIES
constant REQUIRED_ENTRIES
constant ROBOT_SIDE_PREFIXES
constant SIM_REQUIRED
constant SYSTEM
def episode_metrics(mon: 'Monitor', sim: 'Simulator', controllers: 'list') -> 'dict[str, Any]'
def main(argv: 'list[str] | None' = None) -> 'int'
def run_episode(config: 'Config', seed: 'int', scenario: 'Scenario', controller_factory: 'Callable[..., Any]' = <bound method B1Controller.for_robot of <class 'swarmsim.baselines.b1.B1Controller'>>) -> 'EpisodeResult'
```
