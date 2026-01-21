import gradio as gr
import subprocess
import os
import tempfile
import shutil
from pathlib import Path

def evaluate_metrics(data_dir, languages, metrics):
    """Run evaluation scripts and return results"""
    try:
        results = {}
        
        # Run WER evaluation if selected
        if "WER" in metrics:
            lang_flags = []
            for lang in languages:
                if lang == "Chinese":
                    lang_flags.extend(["-c"])
                elif lang == "English":
                    lang_flags.extend(["-e"])
            
            cmd = ["bash", "cal_wer.sh", data_dir] + lang_flags
            result = subprocess.run(cmd, capture_output=True, text=True)
            results["WER"] = result.stdout + "\n" + result.stderr
        
        # Run SIM evaluation if selected
        if "SIM" in metrics:
            lang_flags = []
            for lang in languages:
                if lang == "Chinese":
                    lang_flags.extend(["-c"])
                elif lang == "English":
                    lang_flags.extend(["-e"])
            
            cmd = ["bash", "cal_sim.sh", data_dir] + lang_flags
            result = subprocess.run(cmd, capture_output=True, text=True)
            results["SIM"] = result.stdout + "\n" + result.stderr
        
        # Combine results
        combined_results = ""
        for metric in metrics:
            combined_results += f"\n=== {metric} Results ===\n"
            combined_results += results.get(metric, "No results\n")
        
        return combined_results
    
    except Exception as e:
        return f"Error during evaluation: {str(e)}"

# Define Gradio interface
with gr.Blocks(title="Audio Metrics Evaluation") as demo:
    gr.Markdown("# Audio Metrics Evaluation")
    gr.Markdown("Upload your data directory to evaluate WER and/or SIM metrics.")
    
    with gr.Row():
        with gr.Column():
            data_dir_input = gr.Textbox(label="Data Directory Path", placeholder="/path/to/your/data/directory")
            upload_dir = gr.File(label="Or Upload Data Archive (ZIP/TAR)", file_count="single", 
                                file_types=[".zip", ".tar", ".gz", ".tar.gz"])
            languages = gr.CheckboxGroup(
                choices=["Chinese", "English"],
                label="Select Languages",
                value=["Chinese"]
            )
            metrics = gr.CheckboxGroup(
                choices=["WER", "SIM"],
                label="Select Metrics",
                value=["WER", "SIM"]
            )
            run_btn = gr.Button("Run Evaluation")
        
        with gr.Column():
            output = gr.Textbox(label="Results", lines=20, interactive=False)
    
    def handle_upload_and_evaluate(uploaded_file, data_path, langs, mets):
        # Handle uploaded archive
        if uploaded_file is not None:
            # Extract archive to temporary directory
            temp_extract_dir = tempfile.mkdtemp()
            archive_path = uploaded_file.name
            
            if archive_path.endswith('.zip'):
                subprocess.run(['unzip', archive_path, '-d', temp_extract_dir], check=True)
            elif archive_path.endswith(('.tar', '.tar.gz', '.tgz')):
                subprocess.run(['tar', '-xf', archive_path, '-C', temp_extract_dir], check=True)
            
            # Find the extracted directory (usually the first subdirectory)
            extracted_dirs = [f for f in Path(temp_extract_dir).iterdir() if f.is_dir()]
            if extracted_dirs:
                data_path = str(extracted_dirs[0])
            else:
                # If no subdirectories, use the temp directory itself
                data_path = temp_extract_dir
        
        # Validate inputs
        if not data_path:
            return "Error: Please provide a data directory path or upload an archive."
        
        if not os.path.exists(data_path):
            return f"Error: Data directory does not exist: {data_path}"
        
        if not langs:
            return "Error: Please select at least one language."
        
        if not mets:
            return "Error: Please select at least one metric."
        
        # Run evaluation
        results = evaluate_metrics(data_path, langs, mets)
        return results
    
    run_btn.click(
        fn=handle_upload_and_evaluate,
        inputs=[upload_dir, data_dir_input, languages, metrics],
        outputs=output
    )
    
    # Allow pressing Enter in the textbox to trigger evaluation
    data_dir_input.submit(
        fn=handle_upload_and_evaluate,
        inputs=[upload_dir, data_dir_input, languages, metrics],
        outputs=output
    )

# Launch the app
if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)