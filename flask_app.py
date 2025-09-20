import os
import json
import subprocess
import threading
import shutil
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from werkzeug.utils import secure_filename

# Define base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRAPER_DIR = os.path.join(BASE_DIR, 'google_reviews_scraper')

# Import the report generator
import sys
sys.path.append(SCRAPER_DIR)
from report_generator import generate_report

app = Flask(__name__)
app.secret_key = 'review_scraper_secret_key'

# Create necessary directories
os.makedirs(os.path.join(SCRAPER_DIR, 'output'), exist_ok=True)
os.makedirs(os.path.join(SCRAPER_DIR, 'reports'), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'output'), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'reports'), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'static'), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'templates'), exist_ok=True)

# Global variable to track scraping jobs
scraping_jobs = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scrape', methods=['POST'])
def scrape():
    business_name = request.form.get('business_name')
    location = request.form.get('location', '')
    
    if not business_name:
        flash('Business name is required', 'error')
        return redirect(url_for('index'))
    
    # Generate a unique job ID
    job_id = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Start the scraping process in a background thread
    thread = threading.Thread(
        target=run_scraper,
        args=(job_id, business_name, location)
    )
    thread.daemon = True
    thread.start()
    
    scraping_jobs[job_id] = {
        'business_name': business_name,
        'location': location,
        'status': 'running',
        'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'output_files': [],
        'report_file': None
    }
    
    flash(f'Started scraping reviews for {business_name}', 'success')
    return redirect(url_for('job_status', job_id=job_id))

@app.route('/status/<job_id>')
def job_status(job_id):
    if job_id not in scraping_jobs:
        flash('Job not found', 'error')
        return redirect(url_for('index'))
    
    return render_template('status.html', job=scraping_jobs[job_id], job_id=job_id)

@app.route('/api/status/<job_id>')
def api_job_status(job_id):
    if job_id not in scraping_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify(scraping_jobs[job_id])

@app.route('/results/<job_id>')
def results(job_id):
    if job_id not in scraping_jobs:
        flash('Job not found', 'error')
        return redirect(url_for('index'))
    
    job = scraping_jobs[job_id]
    
    # Load review data if available
    reviews = []
    if job['status'] == 'completed' and job['output_files']:
        json_file = next((f for f in job['output_files'] if f.endswith('.json')), None)
        if json_file:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    reviews = json.load(f)
            except Exception as e:
                flash(f'Error loading review data: {str(e)}', 'error')
    
    return render_template('results.html', job=job, job_id=job_id, reviews=reviews)

@app.route('/download/<path:filename>')
def download_file(filename):
    directory = os.path.dirname(filename)
    filename = os.path.basename(filename)
    return send_from_directory(directory, filename, as_attachment=True)

def run_scraper(job_id, business_name, location):
    """Run the scraper in a background thread"""
    original_dir = os.getcwd()
    try:
        # Build the scrapy command
        cmd = ['scrapy', 'crawl', 'google_reviews']
        
        # Add business name parameter
        cmd.extend(['-a', f'business_name="{business_name}"'])
        
        # Add location parameter if provided
        if location:
            cmd.extend(['-a', f'location="{location}"'])
        
        # Change to the google_reviews_scraper directory
        os.chdir(SCRAPER_DIR)
        
        # Execute the scrapy command
        process = subprocess.run(' '.join(cmd), shell=True, capture_output=True, text=True)
        
        if process.returncode != 0:
            scraping_jobs[job_id]['status'] = 'failed'
            scraping_jobs[job_id]['error'] = process.stderr
            return
        
        # Find output files
        output_dir = os.path.join(SCRAPER_DIR, 'output')
        business_name_safe = business_name.replace(' ', '_')
        
        # Get the most recent files for this business
        output_files = []
        for file in os.listdir(output_dir):
            if business_name_safe in file:
                output_files.append(os.path.join(output_dir, file))
        
        # Sort by modification time (most recent first)
        output_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
        
        # Generate report
        json_file = next((f for f in output_files if f.endswith('.json')), None)
        if json_file:
            # Ensure reports directory exists
            reports_dir = os.path.join(SCRAPER_DIR, 'reports')
            os.makedirs(reports_dir, exist_ok=True)
            
            # Generate the report
            generate_report(json_file)
            
            # Find the generated report
            report_files = []
            for file in os.listdir(reports_dir):
                if business_name_safe in file and file.endswith('_report.txt'):
                    report_files.append(os.path.join(reports_dir, file))
            
            # Sort by modification time (most recent first)
            report_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            
            if report_files:
                scraping_jobs[job_id]['report_file'] = report_files[0]
                
                # Find chart file if it exists
                chart_files = []
                for file in os.listdir(reports_dir):
                    if business_name_safe in file and file.endswith('_chart.png'):
                        chart_files.append(os.path.join(reports_dir, file))
                
                # Sort by modification time (most recent first)
                chart_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
                
                if chart_files:
                    scraping_jobs[job_id]['chart_file'] = chart_files[0]
        
        scraping_jobs[job_id]['status'] = 'completed'
        scraping_jobs[job_id]['output_files'] = output_files
        scraping_jobs[job_id]['end_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
    except Exception as e:
        scraping_jobs[job_id]['status'] = 'failed'
        scraping_jobs[job_id]['error'] = str(e)
    finally:
        # Always return to the original directory
        os.chdir(original_dir)

if __name__ == '__main__':
    app.run(debug=True)