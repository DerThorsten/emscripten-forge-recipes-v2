// Runs a small text-generation model with onnxruntime's C API.
//
// test_ort (node): the CPU provider.
// test_ort_web (browser, compiled with ORT_TEST_WEBGPU): the CPU provider,
// then the WebGPU provider; the two results must agree. No WebGPU adapter is
// a failure, not a skip.
//
// In the threads flavor the env is created with global thread pools (4
// threads), as onnxruntime's own web build does: sessions of a threads build
// use the pools of the env by default (session_options.h), and CreateSession
// fails with a plain CreateEnv.
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <exception>
#include <iostream>
#include <fstream>
#include <memory>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <vector>

#include <emscripten.h>

#include "onnxruntime/core/session/onnxruntime_c_api.h"

static size_t element_size(ONNXTensorElementDataType type) {
    switch (type) {
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT:   return sizeof(float);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_DOUBLE:  return sizeof(double);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_INT64:   return sizeof(int64_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_INT32:   return sizeof(int32_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_INT16:   return sizeof(int16_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_INT8:    return sizeof(int8_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_UINT64:  return sizeof(uint64_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_UINT32:  return sizeof(uint32_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_UINT16:  return sizeof(uint16_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_UINT8:   return sizeof(uint8_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_BOOL:    return sizeof(uint8_t);
    case ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT16: return sizeof(uint16_t);
    default: return 0;
    }
}

static std::string ort_error_to_string(const OrtApi* api, OrtStatus* status) {
    if (status == nullptr) return {};
    const char* msg = api->GetErrorMessage(status);
    std::string text = msg ? msg : "Unknown ONNX Runtime error";
    api->ReleaseStatus(status);
    return text;
}

static void throw_on_error(const OrtApi* api, OrtStatus* status) {
    if (status != nullptr) {
        throw std::runtime_error(ort_error_to_string(api, status));
    }
}

template <typename T>
struct OrtDeleter {
    const OrtApi* api = nullptr;
    void operator()(T* ptr) const {
        if (ptr == nullptr || api == nullptr) return;
        if constexpr (std::is_same_v<T, OrtEnv>) {
            api->ReleaseEnv(ptr);
        } else if constexpr (std::is_same_v<T, OrtSessionOptions>) {
            api->ReleaseSessionOptions(ptr);
        } else if constexpr (std::is_same_v<T, OrtSession>) {
            api->ReleaseSession(ptr);
        } else if constexpr (std::is_same_v<T, OrtMemoryInfo>) {
            api->ReleaseMemoryInfo(ptr);
        } else if constexpr (std::is_same_v<T, OrtRunOptions>) {
            api->ReleaseRunOptions(ptr);
        } else if constexpr (std::is_same_v<T, OrtValue>) {
            api->ReleaseValue(ptr);
        } else if constexpr (std::is_same_v<T, OrtTensorTypeAndShapeInfo>) {
            api->ReleaseTensorTypeAndShapeInfo(ptr);
        } else if constexpr (std::is_same_v<T, OrtTypeInfo>) {
            api->ReleaseTypeInfo(ptr);
        } else if constexpr (std::is_same_v<T, OrtThreadingOptions>) {
            api->ReleaseThreadingOptions(ptr);
        }
    }
};

template <typename T>
using OrtPtr = std::unique_ptr<T, OrtDeleter<T>>;

template <typename T>
static OrtPtr<T> make_ort_ptr(const OrtApi* api, T* ptr = nullptr) {
    return OrtPtr<T>(ptr, OrtDeleter<T>{api});
}

// ---------------------------------------------------------------------- //
// Logging: the env logs at VERBOSE level into this function. It prints
// warnings and errors only, and reads from the "Node placements" messages of
// session creation how many nodes each execution provider got (the only way
// to know that the WebGPU provider really runs the model: nodes it does not
// take silently fall back to the CPU provider).
// ---------------------------------------------------------------------- //
static long g_nodes_webgpu = 0;
static long g_nodes_cpu = 0;

static void ORT_API_CALL log_message(void*, OrtLoggingLevel severity, const char*, const char*,
                                     const char* code_location, const char* message) {
    if (severity >= ORT_LOGGING_LEVEL_WARNING) {
        fprintf(stderr, "[ort %d] %s %s\n", static_cast<int>(severity), code_location, message);
    }
    // " All nodes placed on [<provider>]. Number of nodes: <n>"
    // " Node(s) placed on [<provider>]. Number of nodes: <n>"
    const char* placed = std::strstr(message, "placed on [");
    const char* count = std::strstr(message, "Number of nodes: ");
    if (placed && count) {
        printf("%s\n", message);
        const long n = std::atol(count + std::strlen("Number of nodes: "));
        if (std::strstr(placed, "[WebGpuExecutionProvider]")) g_nodes_webgpu = n;
        if (std::strstr(placed, "[CPUExecutionProvider]")) g_nodes_cpu = n;
    }
}

#ifdef __EMSCRIPTEN_PTHREADS__
static const int NUM_THREADS = 4;
#endif

#ifdef ORT_TEST_WEBGPU
// (needs -sJSPI=1 or -sASYNCIFY=1, as the WebGPU provider itself)
EM_ASYNC_JS(int, has_webgpu_adapter, (), {
    if (!navigator.gpu) {
        console.error("navigator.gpu is undefined");
        return 0;
    }
    const adapter = await navigator.gpu.requestAdapter();
    if (!adapter) {
        console.error("navigator.gpu.requestAdapter() returned null");
        return 0;
    }
    const info = adapter.info || {};
    console.log("WebGPU adapter: vendor=" + info.vendor + " architecture=" + info.architecture +
                " device=" + info.device + " description=" + info.description);
    return 1;
});
#endif

struct Result {
    std::vector<int64_t> shape;
    std::vector<float> values;
};

// Creates a session for the model on the CPU or the WebGPU provider, runs it
// on dummy inputs and returns output 0 (the logits).
static Result run_model(const OrtApi* api, OrtEnv* env, const char* model_path, bool webgpu) {
    printf("---- %s provider\n", webgpu ? "WebGPU" : "CPU");

    OrtSessionOptions* raw_opts = nullptr;
    OrtSession* raw_session = nullptr;
    OrtMemoryInfo* raw_mem_info = nullptr;
    OrtRunOptions* raw_run_opts = nullptr;
    OrtAllocator* allocator = nullptr;

    std::vector<OrtPtr<OrtValue>> input_tensors;
    std::vector<OrtPtr<OrtValue>> output_tensors;
    std::vector<std::vector<uint8_t>> input_buffers;
    std::vector<std::string> input_names;
    std::vector<std::string> output_names;
    size_t num_inputs = 0;
    size_t num_outputs = 0;

    throw_on_error(api, api->CreateSessionOptions(&raw_opts));
    auto opts = make_ort_ptr(api, raw_opts);

    throw_on_error(api, api->SetSessionGraphOptimizationLevel(opts.get(), ORT_DISABLE_ALL));
    if (webgpu) {
        throw_on_error(api, api->SessionOptionsAppendExecutionProvider(opts.get(), "WebGPU", nullptr, nullptr, 0));
    }

    g_nodes_webgpu = 0;
    g_nodes_cpu = 0;
    OrtStatus* create_session_status = api->CreateSession(env, model_path, opts.get(), &raw_session);
    if (create_session_status != nullptr) {
        throw std::runtime_error("CreateSession failed for " + std::string(model_path) + ": " +
                                 ort_error_to_string(api, create_session_status));
    }
    auto session = make_ort_ptr(api, raw_session);

    printf("Nodes on the WebGPU provider: %ld, on the CPU provider: %ld\n", g_nodes_webgpu, g_nodes_cpu);
    if (webgpu && g_nodes_webgpu == 0) {
        throw std::runtime_error("the WebGPU provider got no node of the model");
    }
    if (!webgpu && (g_nodes_webgpu != 0 || g_nodes_cpu == 0)) {
        throw std::runtime_error("the CPU session does not run on the CPU provider");
    }

    // ------------------------------------------------------------------ //
    // Inspect model inputs and outputs.
    // ------------------------------------------------------------------ //
    throw_on_error(api, api->GetAllocatorWithDefaultOptions(&allocator));

    throw_on_error(api, api->SessionGetInputCount(session.get(), &num_inputs));
    printf("Number of inputs : %zu\n", num_inputs);

    for (size_t i = 0; i < num_inputs; ++i) {
        char* name = nullptr;
        throw_on_error(api, api->SessionGetInputName(session.get(), i, allocator, &name));
        input_names.push_back(name);
        allocator->Free(allocator, name);
    }

    throw_on_error(api, api->SessionGetOutputCount(session.get(), &num_outputs));
    printf("Number of outputs: %zu\n", num_outputs);

    for (size_t i = 0; i < num_outputs; ++i) {
        char* name = nullptr;
        throw_on_error(api, api->SessionGetOutputName(session.get(), i, allocator, &name));
        output_names.push_back(name);
        allocator->Free(allocator, name);
    }
    if (num_outputs == 0) {
        throw std::runtime_error("the model has no outputs");
    }

    // ------------------------------------------------------------------ //
    // Build dummy input tensors.
    //
    //    Text-generation models (e.g. GPT-2) typically expect:
    //      input_ids      : int64 [batch=1, seq=6]
    //      attention_mask : int64 [batch=1, seq=6]   (optional)
    //    Any other int64 input receives the same token-id buffer.
    //    past_key_values inputs are empty: no cached tokens yet.
    // ------------------------------------------------------------------ //
    {
        static const int64_t token_ids[] = {101, 7592, 1010, 2129, 2024, 102};
        static const int64_t attention[] = {  1,    1,    1,    1,    1,   1};
        static const int64_t positions[] = {  0,    1,    2,    3,    4,   5};

        throw_on_error(api, api->CreateCpuMemoryInfo(OrtArenaAllocator, OrtMemTypeDefault, &raw_mem_info));
        auto mem_info = make_ort_ptr(api, raw_mem_info);

        input_tensors.resize(num_inputs);
        input_buffers.resize(num_inputs);

        for (size_t i = 0; i < num_inputs; ++i) {
            const std::string& input_name = input_names[i];

            OrtTypeInfo* type_info = nullptr;
            throw_on_error(api, api->SessionGetInputTypeInfo(session.get(), i, &type_info));
            auto owned_type_info = make_ort_ptr(api, type_info);

            const OrtTensorTypeAndShapeInfo* tensor_info = nullptr;
            throw_on_error(api, api->CastTypeInfoToTensorInfo(owned_type_info.get(), &tensor_info));
            if (!tensor_info) {
                throw std::runtime_error("Input " + input_name + " is not a tensor");
            }

            ONNXTensorElementDataType elem_type = ONNX_TENSOR_ELEMENT_DATA_TYPE_UNDEFINED;
            throw_on_error(api, api->GetTensorElementType(tensor_info, &elem_type));
            size_t elem_bytes = element_size(elem_type);
            if (elem_bytes == 0) {
                throw std::runtime_error("Unsupported input element type for " + input_name);
            }

            size_t ndim = 0;
            throw_on_error(api, api->GetDimensionsCount(tensor_info, &ndim));

            std::vector<int64_t> dims(ndim, 1);
            throw_on_error(api, api->GetDimensions(tensor_info, dims.data(), ndim));

            bool is_past = input_name.find("past_key_values") != std::string::npos;
            bool is_input_ids = input_name == "input_ids";
            bool is_attention = input_name.find("attention") != std::string::npos || input_name.find("mask") != std::string::npos;
            bool is_position = input_name.find("position") != std::string::npos;

            for (size_t d = 0; d < dims.size(); ++d) {
                if (dims[d] > 0) continue;
                if (is_past) {
                    dims[d] = (d == 2) ? 0 : 1;
                } else if ((is_input_ids || is_attention || is_position) && dims.size() >= 2) {
                    dims[d] = (d == 0) ? 1 : 6;
                } else {
                    dims[d] = 1;
                }
            }

            size_t elem_count = 1;
            for (int64_t dim : dims) {
                if (dim == 0) {
                    elem_count = 0;
                    break;
                }
                elem_count *= static_cast<size_t>(dim);
            }

            size_t byte_count = elem_count * elem_bytes;
            input_buffers[i].resize(byte_count == 0 ? 1 : byte_count, 0);

            if (elem_type == ONNX_TENSOR_ELEMENT_DATA_TYPE_INT64 && elem_count > 0) {
                const int64_t* src = token_ids;
                if (is_attention) src = attention;
                if (is_position)  src = positions;
                const size_t ncopy = elem_count < 6 ? elem_count : 6;
                for (size_t k = 0; k < ncopy; ++k) {
                    std::memcpy(input_buffers[i].data() + k * sizeof(int64_t), &src[k], sizeof(int64_t));
                }
                const int64_t tail = src[5];
                for (size_t k = ncopy; k < elem_count; ++k) {
                    std::memcpy(input_buffers[i].data() + k * sizeof(int64_t), &tail, sizeof(int64_t));
                }
            }

            OrtValue* raw_value = nullptr;
            throw_on_error(api, api->CreateTensorWithDataAsOrtValue(
                mem_info.get(),
                input_buffers[i].data(),
                byte_count,
                dims.data(),
                dims.size(),
                elem_type,
                &raw_value));
            input_tensors[i] = make_ort_ptr(api, raw_value);
        }
    }

    // ------------------------------------------------------------------ //
    // Run inference.
    // ------------------------------------------------------------------ //
    {
        throw_on_error(api, api->CreateRunOptions(&raw_run_opts));
        auto run_opts = make_ort_ptr(api, raw_run_opts);

        std::vector<const char*> in_ptrs, out_ptrs;
        std::vector<OrtValue*> in_values;
        std::vector<OrtValue*> out_values(num_outputs, nullptr);
        for (const auto& n : input_names)  in_ptrs.push_back(n.c_str());
        for (const auto& n : output_names) out_ptrs.push_back(n.c_str());
        for (auto& v : input_tensors) in_values.push_back(v.get());

        throw_on_error(api, api->Run(
            session.get(), run_opts.get(),
            in_ptrs.data(),  in_values.data(),  num_inputs,
            out_ptrs.data(), num_outputs, out_values.data()));

        output_tensors.resize(num_outputs);
        for (size_t i = 0; i < num_outputs; ++i) {
            output_tensors[i] = make_ort_ptr(api, out_values[i]);
        }

        printf("Inference succeeded.\n");
    }

#ifdef __EMSCRIPTEN_PTHREADS__
    // The threads of the env's pool (the calling thread is one of the
    // NUM_THREADS) are running now.
    {
        const int workers = EM_ASM_INT({ return Object.keys(PThread.pthreads).length; });
        printf("Running pthreads: %d\n", workers);
        if (workers < NUM_THREADS - 1) {
            throw std::runtime_error("onnxruntime's thread pool did not start its threads");
        }
    }
#endif

    // ------------------------------------------------------------------ //
    // Output 0 (the logits): shape and values.
    // ------------------------------------------------------------------ //
    Result result;
    {
        OrtTensorTypeAndShapeInfo* raw_shape_info = nullptr;
        throw_on_error(api, api->GetTensorTypeAndShape(output_tensors[0].get(), &raw_shape_info));
        auto shape_info = make_ort_ptr(api, raw_shape_info);

        size_t ndim = 0;
        throw_on_error(api, api->GetDimensionsCount(shape_info.get(), &ndim));
        result.shape.resize(ndim);
        throw_on_error(api, api->GetDimensions(shape_info.get(), result.shape.data(), ndim));

        printf("  output[0] (\"%s\") shape: [", output_names[0].c_str());
        for (size_t d = 0; d < ndim; ++d)
            printf("%lld%s", (long long)result.shape[d], d + 1 < ndim ? ", " : "");
        printf("]\n");

        ONNXTensorElementDataType elem_type = ONNX_TENSOR_ELEMENT_DATA_TYPE_UNDEFINED;
        throw_on_error(api, api->GetTensorElementType(shape_info.get(), &elem_type));
        if (elem_type != ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT) {
            throw std::runtime_error("output 0 is not a float tensor");
        }
        size_t count = 0;
        throw_on_error(api, api->GetTensorShapeElementCount(shape_info.get(), &count));
        void* data = nullptr;
        throw_on_error(api, api->GetTensorMutableData(output_tensors[0].get(), &data));
        result.values.assign(static_cast<const float*>(data), static_cast<const float*>(data) + count);
    }

    if (result.values.empty()) {
        throw std::runtime_error("output 0 is empty");
    }
    float lo = result.values[0], hi = result.values[0];
    for (float v : result.values) {
        if (!std::isfinite(v)) {
            throw std::runtime_error("output 0 has a value that is not finite");
        }
        lo = v < lo ? v : lo;
        hi = v > hi ? v : hi;
    }
    printf("  output[0]: %zu values in [%g, %g]\n", result.values.size(), lo, hi);
    if (lo == hi) {
        throw std::runtime_error("output 0 is constant");
    }
    return result;
}

static int run_tests() {
    try {
    // Prefer fp32 model first, then fallback to fp16.
    const std::vector<std::string> model_candidates = {
        "../tests/model.onnx",
        "../tests/model_fp16.onnx"
    };
    std::string selected_model;
    for (const auto& candidate : model_candidates) {
        std::ifstream model_file(candidate, std::ios::binary);
        if (model_file.good()) {
            selected_model = candidate;
            break;
        }
    }

    if (selected_model.empty()) {
        fprintf(stderr, "No model file found. Looked for ../tests/model.onnx and ../tests/model_fp16.onnx.\n");
        return 1;
    }

    const char* model_path = selected_model.c_str();
    printf("Testing ONNX Runtime WebAssembly with model: %s\n", model_path);

    const OrtApiBase* base = OrtGetApiBase();
    assert(base != nullptr && "OrtGetApiBase() returned nullptr");
    printf("ONNX Runtime version: %s\n", base->GetVersionString());

    const OrtApi* api = base->GetApi(ORT_API_VERSION);
    assert(api != nullptr && "OrtApi pointer is nullptr");

    OrtEnv* raw_env = nullptr;
#ifdef __EMSCRIPTEN_PTHREADS__
    printf("Threads flavor: env with global thread pools, %d intra-op threads\n", NUM_THREADS);
    OrtThreadingOptions* raw_tp = nullptr;
    throw_on_error(api, api->CreateThreadingOptions(&raw_tp));
    auto tp = make_ort_ptr(api, raw_tp);
    throw_on_error(api, api->SetGlobalIntraOpNumThreads(tp.get(), NUM_THREADS));
    throw_on_error(api, api->SetGlobalInterOpNumThreads(tp.get(), 1));
    throw_on_error(api, api->CreateEnvWithCustomLoggerAndGlobalThreadPools(
        log_message, nullptr, ORT_LOGGING_LEVEL_VERBOSE, "ort_test", tp.get(), &raw_env));
#else
    printf("No-threads flavor\n");
    throw_on_error(api, api->CreateEnvWithCustomLogger(
        log_message, nullptr, ORT_LOGGING_LEVEL_VERBOSE, "ort_test", &raw_env));
#endif
    auto env = make_ort_ptr(api, raw_env);

    const Result cpu = run_model(api, env.get(), model_path, false);

#ifdef ORT_TEST_WEBGPU
    if (!has_webgpu_adapter()) {
        fprintf(stderr, "ORT test failed: no WebGPU adapter\n");
        return 1;
    }
    const Result gpu = run_model(api, env.get(), model_path, true);

    if (gpu.shape != cpu.shape) {
        throw std::runtime_error("the WebGPU and the CPU provider give different output shapes");
    }
    double max_diff = 0, max_abs = 0;
    for (size_t i = 0; i < cpu.values.size(); ++i) {
        const double diff = std::fabs(static_cast<double>(cpu.values[i]) - gpu.values[i]);
        max_diff = diff > max_diff ? diff : max_diff;
        const double a = std::fabs(static_cast<double>(cpu.values[i]));
        max_abs = a > max_abs ? a : max_abs;
    }
    printf("WebGPU against CPU: largest difference %g (largest value %g)\n", max_diff, max_abs);
    if (max_diff > 1e-3 * max_abs) {
        throw std::runtime_error("the WebGPU and the CPU provider give different results");
    }
#else
    printf("The WebGPU provider is not tested here (see test_ort_web)\n");
#endif

    printf("All ONNX Runtime WebAssembly tests passed!\n");
    return 0;
    } catch (const std::exception& ex) {
        fprintf(stderr, "ORT test failed: %s\n", ex.what());
        return 1;
    }
}

int main() {
    const int result = run_tests();
#ifdef ORT_TEST_WEBGPU
    // For browser_test.py. Not Module.onExit: the runtime does not exit
    // when main returns, the WebGPU device keeps it alive.
    EM_ASM({ globalThis.ortTestResult = $0; }, result);
#endif
    return result;
}
