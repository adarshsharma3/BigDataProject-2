from flask import Flask, jsonify, request, render_template
import subprocess
import json
import os

app = Flask(__name__)

SPARK_SUBMIT_CMD = "/opt/spark/bin/spark-submit"
GET_RECOMMENDATIONS_SCRIPT = "get_recommendations.py"
TRAIN_MODEL_SCRIPT = "train_model.py"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend/<int:user_id>', methods=['GET'])
def recommend(user_id):
    try:
        # Run spark-submit to get recommendations
        # We capture stdout to get the JSON output
        result = subprocess.run(
            [SPARK_SUBMIT_CMD, GET_RECOMMENDATIONS_SCRIPT, "--user_id", str(user_id)],
            capture_output=True,
            text=True,
            check=True
        )
        
        # Parse the output. We expect the script to print ONLY the JSON at the end, 
        # or we need to filter for it. 
        # For simplicity, let's assume the script prints a special marker or just the JSON.
        # Let's try to find the JSON part.
        output_lines = result.stdout.split('\n')
        json_output = ""
        for line in output_lines:
            try:
                # Try to parse each line as JSON. 
                # This is a bit hacky but works if the script prints other logs.
                # A better way is to have the script print to a specific file or use a marker.
                # Let's assume the script prints "JSON_START" and "JSON_END" or just the JSON list.
                # For now, let's assume the script will print the JSON as the last non-empty line.
                if line.strip().startswith("[") and line.strip().endswith("]"):
                     json_output = line.strip()
                     break
            except:
                continue
        
        if not json_output:
             # If simple parsing fails, try to parse the whole stdout if it's clean enough
             # or look for a specific marker we will add to the script.
             # Let's go with a marker approach in the script: "JSON_OUTPUT: [...]"
             for line in output_lines:
                 if line.startswith("JSON_OUTPUT:"):
                     json_output = line.replace("JSON_OUTPUT:", "").strip()
                     break

        if json_output:
            recommendations = json.loads(json_output)
            return jsonify({"user_id": user_id, "recommendations": recommendations})
        else:
            return jsonify({"error": "Could not parse recommendations from Spark output", "raw_output": result.stdout}), 500

    except subprocess.CalledProcessError as e:
        return jsonify({"error": "Spark job failed", "details": e.stderr}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/train', methods=['POST'])
def train():
    try:
        subprocess.run(
            [SPARK_SUBMIT_CMD, TRAIN_MODEL_SCRIPT],
            check=True,
            capture_output=True
        )
        return jsonify({"message": "Model training completed successfully."})
    except subprocess.CalledProcessError as e:
        return jsonify({"error": "Training failed", "details": e.stderr}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5052)
