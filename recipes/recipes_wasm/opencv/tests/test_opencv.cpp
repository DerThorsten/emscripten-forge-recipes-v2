#include <opencv2/core.hpp>
#include <opencv2/dnn.hpp>
#include <opencv2/gapi.hpp>
#include <opencv2/gapi/s11n.hpp>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <opencv2/objdetect.hpp>
#include <opencv2/shape.hpp>
#include <opencv2/stitching.hpp>
#include <opencv2/video/tracking.hpp>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <regex>
#include <string>
#include <vector>

#define CHECK(cond, msg) \
    do { \
        if (!(cond)) { \
            std::cerr << "FAIL: " << msg << std::endl; \
            std::exit(1); \
        } \
    } while(0)

static int run() {
    std::string version = cv::getVersionString();
    std::cout << "OpenCV version: " << version << std::endl;
    CHECK(!version.empty(), "getVersionString returned empty");

    cv::Mat m(3, 3, CV_32FC1);
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            m.at<float>(i, j) = static_cast<float>(i * 3 + j);
        }
    }
    CHECK(m.rows == 3 && m.cols == 3, "Mat dimensions wrong");
    CHECK(m.at<float>(0, 0) == 0.0f, "Mat value (0,0) wrong");
    CHECK(m.at<float>(2, 2) == 8.0f, "Mat value (2,2) wrong");

    cv::Mat doubled = m * 2.0f;
    CHECK(doubled.at<float>(1, 1) == 8.0f, "Mat scalar multiply wrong");

    cv::Mat img(12, 16, CV_8UC3);
    for (int y = 0; y < img.rows; ++y) {
        for (int x = 0; x < img.cols; ++x) {
            img.at<cv::Vec3b>(y, x) = cv::Vec3b(
                static_cast<uchar>((x * 17) % 256),
                static_cast<uchar>((y * 29) % 256),
                static_cast<uchar>(((x + y) * 11) % 256));
        }
    }
    CHECK(img.channels() == 3, "generated image channels wrong");

    bool have_jpeg_writer = cv::haveImageWriter(".jpg");
    std::cout << "  haveImageWriter(.jpg)=" << have_jpeg_writer << std::endl;
    CHECK(have_jpeg_writer, "JPEG writer unavailable");
    std::vector<uchar> jpeg_buf;
    CHECK(cv::imencode(".jpg", img, jpeg_buf), "imencode JPEG failed");
    cv::Mat jpeg_decoded = cv::imdecode(jpeg_buf, cv::IMREAD_COLOR);
    CHECK(jpeg_decoded.size() == img.size() && jpeg_decoded.type() == img.type(),
          "JPEG roundtrip dimensions or type wrong");

    std::vector<uchar> png_buf;
    bool png_ok = cv::imencode(".png", img, png_buf);
    CHECK(png_ok, "imencode PNG failed");
    CHECK(!png_buf.empty(), "PNG buffer empty");
    std::cout << "PNG encoded size: " << png_buf.size() << " bytes" << std::endl;
    cv::Mat decoded = cv::imdecode(png_buf, cv::IMREAD_COLOR);
    CHECK(!decoded.empty(), "imdecode PNG failed");
    CHECK(decoded.rows == img.rows && decoded.cols == img.cols, "decoded image size wrong");
    CHECK(decoded.channels() == 3, "decoded image channels wrong");

    cv::Mat gray;
    cv::cvtColor(decoded, gray, cv::COLOR_BGR2GRAY);
    CHECK(gray.rows == img.rows && gray.cols == img.cols, "gray image size wrong");
    CHECK(gray.channels() == 1, "gray image channels wrong");

    cv::Mat resized;
    cv::resize(gray, resized, cv::Size(8, 8));
    CHECK(resized.rows == 8 && resized.cols == 8, "resized image size wrong");

    cv::Mat blurred;
    cv::GaussianBlur(resized, blurred, cv::Size(3, 3), 0);
    CHECK(blurred.rows == 8 && blurred.cols == 8, "blurred image size wrong");

    // text is drawn with opencv's bundled harfbuzz (liblibharfbuzz.a)
    cv::Mat canvas(60, 200, CV_8UC3, cv::Scalar(0, 0, 0));
    cv::putText(canvas, "wasm", cv::Point(10, 40), cv::FONT_HERSHEY_SIMPLEX, 1.0, cv::Scalar(255, 255, 255));
    CHECK(cv::countNonZero(canvas.reshape(1)) > 0, "putText drew nothing");

    cv::KalmanFilter kf(2, 1);
    CHECK(kf.statePre.rows == 2, "KalmanFilter state size wrong");

    cv::QRCodeDetector qr_detector;
    qr_detector.setEpsX(0.3).setEpsY(0.4).setUseAlignmentMarkers(true);
    CHECK(true, "QRCodeDetector basic configuration failed");

    auto hausdorff = cv::createHausdorffDistanceExtractor();
    CHECK(static_cast<bool>(hausdorff), "HausdorffDistanceExtractor creation failed");

    auto stitcher = cv::Stitcher::create(cv::Stitcher::PANORAMA);
    CHECK(static_cast<bool>(stitcher), "Stitcher creation failed");

    cv::Mat dnn_input(2, 2, CV_32FC3, cv::Scalar(1.0f, 2.0f, 3.0f));
    cv::Mat blob = cv::dnn::blobFromImage(dnn_input);
    CHECK(!blob.empty(), "dnn blobFromImage returned empty blob");
    CHECK(blob.dims == 4, "dnn blob should be 4-dimensional");

    cv::GMat in;
    cv::GComputation graph(in, in);
    CHECK(!cv::gapi::serialize(graph).empty(), "G-API graph serialization failed");

    // gdal, gdcm and openjpeg are the packages of the channel ("build" would
    // be opencv's bundled openjpeg)
    const std::string build_info = cv::getBuildInformation();
    CHECK(std::regex_search(build_info, std::regex("GDAL:\\s+\\S*libgdal\\.a")), "build info: no GDAL");
    CHECK(std::regex_search(build_info, std::regex("GDCM:\\s+YES")), "build info: no GDCM");
    CHECK(std::regex_search(build_info, std::regex("JPEG 2000:\\s+OpenJPEG")), "build info: JPEG 2000 is not OpenJPEG");
    CHECK(build_info.find("Protobuf") != std::string::npos, "build info missing Protobuf");

    // (square: opencv's DICOM decoder mixes up width and height)
    cv::Mat small(64, 64, CV_8UC1);
    for (int i = 0; i < 64 * 64; ++i) {
        small.data[i] = static_cast<uchar>(i % 251);
    }

    // JPEG 2000 with OpenJPEG (through a file: imencode needs cv::tempfile,
    // which opencv does not have on emscripten)
    CHECK(cv::imwrite("image.jp2", small, {cv::IMWRITE_JPEG2000_COMPRESSION_X1000, 1000}),
          "imwrite JPEG 2000 failed");
    cv::Mat jp2_decoded = cv::imread("image.jp2", cv::IMREAD_UNCHANGED);
    CHECK(jp2_decoded.size() == small.size() && cv::norm(jp2_decoded, small, cv::NORM_INF) == 0,
          "JPEG 2000 roundtrip wrong");

    // a minimal DICOM file (secondary capture, 8 bit grayscale) with GDCM
    {
        std::string meta, data;
        auto element = [](std::string& out, int group, int number, const char* vr, std::string value) {
            if (value.size() % 2) {
                value += std::string(vr) == "CS" ? ' ' : '\0';
            }
            auto put = [&out](unsigned v, int bytes) {
                for (int i = 0; i < bytes; ++i) out += static_cast<char>((v >> (8 * i)) & 0xFF);
            };
            put(group, 2);
            put(number, 2);
            out += vr;
            if (std::string(vr) == "OB") {
                put(0, 2);
                put(value.size(), 4);
            } else {
                put(value.size(), 2);
            }
            out += value;
        };
        auto us = [](int v) { return std::string{static_cast<char>(v & 0xFF), static_cast<char>(v >> 8)}; };
        const std::string sop_class = "1.2.840.10008.5.1.4.1.1.7";
        element(meta, 2, 1, "OB", std::string("\0\1", 2));
        element(meta, 2, 2, "UI", sop_class);
        element(meta, 2, 3, "UI", "1.2.3.4");
        element(meta, 2, 0x10, "UI", "1.2.840.10008.1.2.1");
        element(meta, 2, 0x12, "UI", "1.2.3.5");
        element(data, 8, 0x16, "UI", sop_class);
        element(data, 8, 0x18, "UI", "1.2.3.4");
        element(data, 0x28, 2, "US", us(1));
        element(data, 0x28, 4, "CS", "MONOCHROME2");
        element(data, 0x28, 0x10, "US", us(small.rows));
        element(data, 0x28, 0x11, "US", us(small.cols));
        element(data, 0x28, 0x100, "US", us(8));
        element(data, 0x28, 0x101, "US", us(8));
        element(data, 0x28, 0x102, "US", us(7));
        element(data, 0x28, 0x103, "US", us(0));
        element(data, 0x7FE0, 0x10, "OB", std::string(reinterpret_cast<const char*>(small.data), small.total()));
        std::string length;
        const unsigned n = static_cast<unsigned>(meta.size());
        element(length, 2, 0, "UL", std::string{static_cast<char>(n & 0xFF), static_cast<char>(n >> 8), '\0', '\0'});
        std::ofstream("image.dcm", std::ios::binary) << std::string(128, '\0') << "DICM" << length << meta << data;
    }
    cv::Mat dicom = cv::imread("image.dcm", cv::IMREAD_UNCHANGED);
    CHECK(!dicom.empty(), "imread of a DICOM file failed");
    CHECK(dicom.size() == small.size() && cv::norm(dicom, small, cv::NORM_INF) == 0, "DICOM pixels wrong");

    // an ESRI ASCII grid: only GDAL can read it
    std::ofstream("grid.asc") << "ncols 4\nnrows 3\nxllcorner 0\nyllcorner 0\ncellsize 1\nNODATA_value -9999\n"
                              << "1.5 2.5 3.5 4.5\n5.5 6.5 7.5 8.5\n9.5 10.5 11.5 12.5\n";
    cv::Mat grid = cv::imread("grid.asc", cv::IMREAD_LOAD_GDAL | cv::IMREAD_ANYDEPTH);
    CHECK(!grid.empty(), "imread of an ESRI ASCII grid failed");
    CHECK(grid.rows == 3 && grid.cols == 4, "ESRI ASCII grid size wrong");
    cv::Mat grid_values;
    grid.convertTo(grid_values, CV_32F);
    CHECK(grid_values.at<float>(0, 0) == 1.5f && grid_values.at<float>(2, 3) == 12.5f,
          "ESRI ASCII grid values wrong");

    std::vector<uchar> processed_png_buf;
    bool processed_png_ok = cv::imencode(".png", blurred, processed_png_buf);
    CHECK(processed_png_ok, "processed imencode PNG failed");
    CHECK(!processed_png_buf.empty(), "processed PNG buffer empty");
    std::cout << "Processed PNG encoded size: " << processed_png_buf.size() << " bytes" << std::endl;

    std::cout << "All tests passed!" << std::endl;
    return 0;
}

int main() {
    try {
        return run();
    } catch (const std::exception& e) {
        std::cerr << "FAIL: exception: " << e.what() << std::endl;
        return 1;
    }
}
