const WIDEST: usize = 128;
type Code = (u32, u32, u32);

const fn exp_golomb(k: u32) -> Code {
    (0, k, k + 1)
}

/// Table 9, by |previous DC difference| (3 and above share the last).
const DC_CODES: [Code; 4] = [exp_golomb(0), exp_golomb(1), (1, 2, 3), exp_golomb(3)];
/// Table 10, by the previous run (15 and above share the last).
const RUN_CODES: [Code; 16] = [
    (2, 0, 1),
    (2, 0, 1),
    (1, 0, 1),
    (1, 0, 1),
    exp_golomb(0),
    (1, 1, 2),
    (1, 1, 2),
    (1, 1, 2),
    (1, 1, 2),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(2),
];
/// Table 11, by the previous level symbol (8 and above share the last).
const LEVEL_CODES: [Code; 9] = [
    (2, 0, 2),
    (1, 0, 1),
    (2, 0, 1),
    exp_golomb(0),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(1),
    exp_golomb(2),
];

const PROGRESSIVE_SCAN: [u8; 64] = [
    0, 1, 4, 5, 16, 17, 21, 22, //
    2, 3, 6, 7, 18, 20, 23, 28, //
    8, 9, 12, 13, 19, 24, 27, 29, //
    10, 11, 14, 15, 25, 26, 30, 31, //
    32, 33, 37, 38, 45, 46, 53, 54, //
    34, 36, 39, 44, 47, 52, 55, 60, //
    35, 40, 43, 48, 51, 56, 59, 61, //
    41, 42, 49, 50, 57, 58, 62, 63,
];
