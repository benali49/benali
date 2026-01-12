#!/bin/bash
# 🚀 سكريبت نشر جمعية القادة على Google Cloud Run
# Association of Leaders Deployment Script

# الألوان للإخراج
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# المتغيرات
PROJECT_ID=${1:-""}
REGION=${2:-"europe-west1"}
SERVICE_NAME="mazdhaer-app"
IMAGE_NAME="mazdhaer-app"

# وظائف مساعدة
print_header() {
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}! $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# التحقق من المتطلبات
check_requirements() {
    print_header "التحقق من المتطلبات"

    # التحقق من gcloud
    if ! command -v gcloud &> /dev/null; then
        print_error "gcloud CLI غير مثبت"
        echo "قم بتثبيته من: https://cloud.google.com/sdk/docs/install"
        exit 1
    fi
    print_success "gcloud CLI مثبت"

    # التحقق من Docker
    if ! command -v docker &> /dev/null; then
        print_warning "Docker غير مثبت (اختياري - ستتم البناء على Google Cloud)"
    else
        print_success "Docker مثبت"
    fi
}

# طلب معرّف المشروع
get_project_id() {
    if [ -z "$PROJECT_ID" ]; then
        print_header "إعداد المشروع"
        print_info "قائمة مشاريعك الحالية:"
        gcloud projects list --format="table(projectId)" | head -10
        
        echo -e "\n${YELLOW}أدخل معرّف مشروعك (Project ID):${NC}"
        read PROJECT_ID

        if [ -z "$PROJECT_ID" ]; then
            print_error "لم يتم إدخال معرّف المشروع"
            exit 1
        fi
    fi
    
    print_success "معرّف المشروع: $PROJECT_ID"
}

# تسجيل الدخول
login() {
    print_header "تسجيل الدخول"
    gcloud auth login
}

# إعداد المشروع
setup_project() {
    print_header "إعداد المشروع"

    print_info "اضبط المشروع النشط..."
    gcloud config set project $PROJECT_ID
    print_success "تم ضبط المشروع"

    print_info "تفعيل الخدمات المطلوبة..."
    gcloud services enable run.googleapis.com \
        containerregistry.googleapis.com \
        cloudbuild.googleapis.com
    print_success "تم تفعيل الخدمات"
}

# بناء الصورة والنشر
build_and_deploy() {
    print_header "البناء والنشر"

    print_info "بناء الصورة Docker..."
    gcloud builds submit --tag gcr.io/$PROJECT_ID/$IMAGE_NAME --timeout=3600

    if [ $? -ne 0 ]; then
        print_error "فشل بناء الصورة"
        exit 1
    fi
    print_success "تم بناء الصورة بنجاح"

    print_info "نشر الخدمة على Cloud Run..."
    gcloud run deploy $SERVICE_NAME \
        --image gcr.io/$PROJECT_ID/$IMAGE_NAME \
        --platform managed \
        --region $REGION \
        --allow-unauthenticated \
        --memory 512Mi \
        --cpu 1 \
        --timeout 3600 \
        --set-env-vars "SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')"

    if [ $? -ne 0 ]; then
        print_error "فشل النشر"
        exit 1
    fi
    print_success "تم النشر بنجاح!"
}

# عرض معلومات الخدمة
show_service_info() {
    print_header "معلومات الخدمة"

    echo -e "\n${BLUE}تفاصيل الخدمة:${NC}"
    gcloud run services describe $SERVICE_NAME \
        --region $REGION \
        --platform managed \
        --format="table(status.url, status.latestCreatedRevisionName)"

    print_info "الرابط الكامل:"
    SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
        --region $REGION \
        --platform managed \
        --format="value(status.url)")
    
    echo -e "${GREEN}$SERVICE_URL${NC}"
}

# ربط النطاق (اختياري)
setup_domain() {
    print_header "ربط النطاق (اختياري)"
    
    echo -e "\n${YELLOW}هل تريد ربط نطاق مخصص؟ (y/n)${NC}"
    read -r response
    
    if [[ "$response" == "y" || "$response" == "Y" ]]; then
        echo -e "\n${YELLOW}أدخل اسم النطاق (مثل: mazdhaer.org):${NC}"
        read DOMAIN_NAME

        if [ ! -z "$DOMAIN_NAME" ]; then
            gcloud run domain-mappings create \
                --service=$SERVICE_NAME \
                --domain=$DOMAIN_NAME \
                --region=$REGION

            if [ $? -eq 0 ]; then
                print_success "تم ربط النطاق بنجاح"
                print_info "تحديث سجلات DNS عند مزود النطاق:"
                gcloud run domain-mappings describe $DOMAIN_NAME \
                    --format="value(status.resourceRecords[0].rrdata[0])"
            else
                print_warning "قد يكون النطاق مرتبطاً بالفعل"
            fi
        fi
    fi
}

# عرض السجلات
show_logs() {
    print_header "عرض السجلات"
    
    echo -e "\n${BLUE}آخر 20 سطر من السجلات:${NC}\n"
    gcloud run logs read $SERVICE_NAME \
        --region $REGION \
        --limit 20
}

# الخطوة الرئيسية
main() {
    clear
    
    print_header "🚀 نشر جمعية القادة على Google Cloud Run"
    
    check_requirements
    
    echo -e "\n${YELLOW}اختر العملية:${NC}"
    echo "1. نشر كامل (تسجيل دخول + إعداد + بناء + نشر)"
    echo "2. نشر فقط (بدون تسجيل دخول)"
    echo "3. عرض معلومات الخدمة"
    echo "4. عرض السجلات"
    echo "5. خروج"
    
    read -r choice

    case $choice in
        1)
            login
            get_project_id
            setup_project
            build_and_deploy
            show_service_info
            setup_domain
            ;;
        2)
            get_project_id
            setup_project
            build_and_deploy
            show_service_info
            ;;
        3)
            get_project_id
            show_service_info
            ;;
        4)
            get_project_id
            show_logs
            ;;
        5)
            echo "وداعاً! 👋"
            exit 0
            ;;
        *)
            print_error "اختيار غير صحيح"
            exit 1
            ;;
    esac

    echo -e "\n${GREEN}✓ انتهت العملية بنجاح!${NC}"
}

# تشغيل
main
