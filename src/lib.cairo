use core::hash::HashStateTrait;
use core::poseidon::PoseidonTrait;

// --- Domain separation tags (short strings as felts) ---
mod benchmark_runner;
mod hasher;
const PK_DOMAIN: felt252 = 'pk';   // "pk"
const SIG_DOMAIN: felt252 = 'sig'; // "sig"

// ---------- Poseidon builtin implementation ----------

fn hash_pk_poseidon(sk: felt252) -> felt252 {
    // H_pk(s) = Poseidon(PK_DOMAIN, s)
    PoseidonTrait::new()
        .update(PK_DOMAIN)
        .update(sk)
        .finalize()
}

fn hash_sig_poseidon(m_hash: felt252, sk: felt252) -> felt252 {
    // H_sig(m, s) = Poseidon(SIG_DOMAIN, m, s)
    PoseidonTrait::new()
        .update(SIG_DOMAIN)
        .update(m_hash)
        .update(sk)
        .finalize()
}

/// STARK statement:
///   ∃ sk such that:
///      pk  = H_pk(sk)
///      sig = H_sig(m_hash, sk)
#[executable]
fn main_sig(m_hash: felt252, pk: felt252, sig: felt252, sk: felt252) {
    let pk_expected = hash_pk_poseidon(sk);
    assert(pk_expected == pk, 'bad pk');

    let sig_expected = hash_sig_poseidon(m_hash, sk);
    assert(sig_expected == sig, 'bad sig');
}
