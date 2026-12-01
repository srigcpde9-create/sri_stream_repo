
pipeline {
    agent any

    environment {
        PYTHON = 'C:\\Users\\dell\\AppData\\Local\\Programs\\Python\\Python310\\python.exe'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out source code'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '"%PYTHON%" -m pip install -r apache_beam/requirements.txt'
            }
        }

        stage('Python Syntax Check') {
            steps {
                bat '"%PYTHON%" -m py_compile apache_beam/main.py'
            }
        }

        stage('Run Unit Tests') {
            steps {
                bat '"%PYTHON%" -m unittest discover -s tests -v'
            }
        }
    }

    post {
        success {
            echo 'CI Pipeline completed successfully!'
        }

        failure {
            echo 'CI Pipeline failed. Check the console output.'
        }
    }
}
