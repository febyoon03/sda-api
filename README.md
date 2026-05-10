# SDA-API · Satellite Data Ingestion & Anomaly Scoring

## 프로젝트 소개
위성 TLE 데이터를 등록·조회하고 이상 탐지 스코어를 산출하는
FastAPI 기반 REST API입니다.
SDA(우주 상황 인식) 프레임워크의 백엔드 데이터 계층을 구현합니다.

## 주요 기능
- `GET /satellites` : 전체 위성 목록 조회
- `POST /satellites` : 위성 데이터 등록 + 이상 탐지 자동 분석
- `GET /satellites/{id}` : 특정 위성 상세 조회
- `GET /satellites/{id}/risk` : 위험도 조회
- `GET /satellites/anomalies/list` : 이상 탐지 목록 조회
- Docker 컨테이너화 + AWS EC2 배포
- restart: always 정책 적용

## 기술 스택
- Backend: FastAPI
- Container: Docker
- Deployment: AWS EC2 (Amazon Linux 2023)
- Port: 80

## 실행 방법
```bash
# 로컬 실행
docker compose up --build

# EC2 배포
sudo docker build -t sda-api .
sudo docker run -d -p 80:8000 --restart always --name sda-api sda-api
```

## API 엔드포인트
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | / | 서비스 정보 |
| GET | /satellites | 전체 위성 목록 |
| POST | /satellites | 위성 데이터 등록 |
| GET | /satellites/{id} | 특정 위성 조회 |
| GET | /satellites/{id}/risk | 위험도 조회 |
| GET | /satellites/anomalies/list | 이상 탐지 목록 |

## 배포
AWS EC2: `http://18.207.162.229`

## 향후 계획
- Streamlit 프론트엔드 연동
- ML 기반 이상 탐지 모델 적용
