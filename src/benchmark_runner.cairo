use core::hash::HashStateTrait;
use core::poseidon::PoseidonTrait;

const PK_DOMAIN: felt252 = 'pk';
const SIG_DOMAIN: felt252 = 'sig';

fn hash_pk_poseidon(sk: felt252) -> felt252 {
    PoseidonTrait::new()
        .update(PK_DOMAIN)
        .update(sk)
        .finalize()
}

fn hash_sig_poseidon(m_hash: felt252, sk: felt252) -> felt252 {
    PoseidonTrait::new()
        .update(SIG_DOMAIN)
        .update(m_hash)
        .update(sk)
        .finalize()
}

fn run_loop(count: u32, seed: felt252) {
    if count == 0 {
        return;
    }

    // Pseudo-random generation
    // seed = Poseidon(seed)
    let next_seed = PoseidonTrait::new().update(seed).finalize();
    let sk = next_seed;
    
    let next_seed_2 = PoseidonTrait::new().update(next_seed).finalize();
    let m_hash = next_seed_2;

    // Compute
    let pk = hash_pk_poseidon(sk);
    let sig = hash_sig_poseidon(m_hash, sk);

    // Verify (simulate check)
    assert(pk == hash_pk_poseidon(sk), 'pk fail');
    assert(sig == hash_sig_poseidon(m_hash, sk), 'sig fail');

    run_loop(count - 1, next_seed_2)
}

#[executable]
fn main() {
    // Run 1 iteration (single signature)
    run_loop(1, 'seed');
}
