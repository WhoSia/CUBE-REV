//! Byte-exact Rust port of
//! `scripts/cuberev-observation/audit_r030_connected_graph.cpp`.

fn main() {
    print!("{}", cuberev_core::r030::connected_graph::run());
}
