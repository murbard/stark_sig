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

#[executable]
fn main(args: Array<felt252>) -> felt252 {
    if args.len() == 0 {
        0
    } else {
        1
    }
}
