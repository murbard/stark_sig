import subprocess
import time
import re
import os

SCARB_BIN = "/home/arthurb/.local/bin/scarb"

def run_command(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"Command failed: {' '.join(cmd)}\nStderr: {result.stderr}")
    return result.stdout

def build_project():
    print("Building project...")
    run_command([SCARB_BIN, "build"])

def run_benchmark():
    print("Running benchmark loop in Cairo...")
    start_time = time.time()
    cmd = [SCARB_BIN, "execute", "--executable-name", "benchmark_runner"]
    run_command(cmd)
    end_time = time.time()
    return end_time - start_time

def run_prove():
    print("\nGenerating proof (this may take a while)...")
    cmd = [SCARB_BIN, "prove", "--execute", "--executable-name", "benchmark_runner"]
    
    # Run command and capture output
    # Note: scarb prove prints to stdout/stderr
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"Prove command failed: {' '.join(cmd)}\nStderr: {result.stderr}")
    
    output = result.stdout
    # Extract proof path
    match = re.search(r"Saving proof to: (.+)", output)
    if not match:
        # Fallback: try to find it in stderr if printed there
        match = re.search(r"Saving proof to: (.+)", result.stderr)
        
    if match:
        proof_path = match.group(1).strip()
        return proof_path
    else:
        raise Exception("Could not find proof path in output")

def get_file_size(path):
    return os.path.getsize(path)

def main():
    try:
        build_project()
        
        num_iterations = 1
        total_time = run_benchmark()
        
        print(f"\nVM Execution time (trace generation): {total_time:.4f}s")
        
        # Generate proof and measure size
        start_prove_time = time.time()
        # We need to ensure we generate a PIE for Stone. 
        # scarb prove --execute generates a PIE internally but might not expose it easily if we don't ask.
        # But wait, scarb execute --output cairo-pie works with bootloader.
        # Let's run prove first (Stwo) which does execution.
        proof_path = run_prove()
        end_prove_time = time.time()
        proving_time = end_prove_time - start_prove_time
        
        
        proof_size = get_file_size(proof_path)
        
        print(f"\nProving time (Stwo): {proving_time:.4f}s")
        print(f"Proof generated at: {proof_path}")
        print(f"Total proof size (Stwo, {num_iterations} signature): {proof_size} bytes")
        
        # Stone Prover Benchmark
        print("\n--- Stone Prover Benchmark ---")
        stone_cli = "/home/arthurb/.stone/v0.2.1/stone-prover-cli"
        if os.path.exists(stone_cli):
            print("Generating Cairo PIE for Stone...")
            # Run scarb execute and capture output to find PIE path
            cmd_pie = [SCARB_BIN, "execute", "--executable-name", "benchmark_runner", "--target", "bootloader", "--output", "cairo-pie"]
            result_pie = subprocess.run(cmd_pie, capture_output=True, text=True)
            
            if result_pie.returncode != 0:
                print("Failed to generate Cairo PIE.")
                print(result_pie.stderr)
            else:
                # Extract PIE path
                match_pie = re.search(r"Saving output to: (.+)", result_pie.stdout)
                if match_pie:
                    pie_path = match_pie.group(1).strip()
                    print(f"PIE generated at: {pie_path}")
                    
                    print("Generating Stone proof (this may take a while)...")
                    stone_proof_path = "stone_proof.json"
                    
                    # Clean up old proof file
                    if os.path.exists(stone_proof_path):
                        os.remove(stone_proof_path)
                        
                    # stone-prover-cli prove <pie_path> --output-file <stone_proof_path>
                    cmd_stone = [stone_cli, "prove", pie_path, "--output-file", stone_proof_path]
                    
                    # Add stone dir to PATH so it can find cpu_air_prover
                    stone_dir = os.path.dirname(stone_cli)
                    env = os.environ.copy()
                    env["PATH"] = stone_dir + os.pathsep + env["PATH"]
                    
                    start_stone = time.time()
                    result_stone = subprocess.run(cmd_stone, capture_output=True, text=True, env=env)
                    end_stone = time.time()
                    
                    if result_stone.returncode == 0:
                        stone_time = end_stone - start_stone
                        if os.path.exists(stone_proof_path):
                            stone_proof_size = get_file_size(stone_proof_path)
                            print(f"Proving time (Stone): {stone_time:.4f}s")
                            print(f"Proof generated at: {stone_proof_path}")
                            print(f"Total proof size (Stone, {num_iterations} signature): {stone_proof_size} bytes")
                        else:
                            print("Stone prover reported success but output file not found.")
                            print("Stdout:", result_stone.stdout)
                            print("Stderr:", result_stone.stderr)
                    else:
                        print("Stone prover failed.")
                        print("Stdout:", result_stone.stdout)
                        print("Stderr:", result_stone.stderr)
                else:
                    print("Could not parse PIE path from scarb output.")
                    print(result_pie.stdout)
        else:
            print("Stone prover not found. Skipping.")

        print("\nNote: 'VM Execution time' is the time to run the logic and generate the trace.")
        print("'Proving time' is the time to generate the cryptographic proof from the trace.")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
