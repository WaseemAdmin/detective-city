// Save the mix rendered by the Unreal process alone through Windows Core Audio.
// API reference: Microsoft Learn, Application loopback audio capture.
#include <Windows.h>
#include <audioclient.h>
#include <audioclientactivationparams.h>
#include <mmdeviceapi.h>
#include <wrl.h>
#include <atomic>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <vector>

#pragma comment(lib, "Mmdevapi.lib")
#pragma comment(lib, "Ole32.lib")

using Microsoft::WRL::ComPtr;
using Microsoft::WRL::FtmBase;
using Microsoft::WRL::Make;
using Microsoft::WRL::RuntimeClass;
using Microsoft::WRL::RuntimeClassFlags;
using Microsoft::WRL::ClassicCom;

struct Activation final : RuntimeClass<RuntimeClassFlags<ClassicCom>,
                                       IActivateAudioInterfaceCompletionHandler, FtmBase>
{
    ComPtr<IAudioClient> Client;
    HRESULT Result = E_PENDING;
    std::atomic<bool> Complete = false;

    HRESULT STDMETHODCALLTYPE ActivateCompleted(IActivateAudioInterfaceAsyncOperation* operation) override
    {
        ComPtr<IUnknown> active;
        const HRESULT query = operation->GetActivateResult(&Result, &active);
        if (FAILED(query)) Result = query;
        if (SUCCEEDED(Result)) Result = active.As(&Client);
        Complete.store(true);
        return S_OK;
    }
};

struct WaveHeader
{
    char Riff[4] = {'R','I','F','F'};
    DWORD Length = 36;
    char Wave[4] = {'W','A','V','E'};
    char Fmt[4] = {'f','m','t',' '};
    DWORD FormatLength = 16;
    WORD Format = WAVE_FORMAT_PCM;
    WORD Channels = 2;
    DWORD Rate = 44100;
    DWORD BytesPerSecond = 176400;
    WORD Alignment = 4;
    WORD Bits = 16;
    char Data[4] = {'d','a','t','a'};
    DWORD DataLength = 0;
};
static_assert(sizeof(WaveHeader) == 44);

HRESULT Capture(DWORD pid, const std::filesystem::path& path)
{
    const HANDLE target = OpenProcess(SYNCHRONIZE, FALSE, pid);
    if (!target) return HRESULT_FROM_WIN32(GetLastError());
    struct CloseProcess { HANDLE Value; ~CloseProcess() { CloseHandle(Value); } } close{target};
    AUDIOCLIENT_ACTIVATION_PARAMS settings{};
    settings.ActivationType = AUDIOCLIENT_ACTIVATION_TYPE_PROCESS_LOOPBACK;
    settings.ProcessLoopbackParams = {pid, PROCESS_LOOPBACK_MODE_INCLUDE_TARGET_PROCESS_TREE};
    PROPVARIANT params{};
    params.vt = VT_BLOB;
    params.blob = {sizeof(settings), reinterpret_cast<BYTE*>(&settings)};
    auto callback = Make<Activation>();
    if (!callback) return E_OUTOFMEMORY;
    ComPtr<IActivateAudioInterfaceAsyncOperation> activation;
    HRESULT result = ActivateAudioInterfaceAsync(VIRTUAL_AUDIO_DEVICE_PROCESS_LOOPBACK,
        __uuidof(IAudioClient), &params, callback.Get(), &activation);
    if (FAILED(result)) return result;
    const auto start = GetTickCount64();
    while (!callback->Complete.load() && GetTickCount64() - start < 8000) Sleep(10);
    if (!callback->Complete.load()) return HRESULT_FROM_WIN32(ERROR_TIMEOUT);
    if (FAILED(callback->Result)) return callback->Result;
    auto& client = callback->Client;
    WaveHeader header;
    WAVEFORMATEX format{header.Format,header.Channels,header.Rate,header.BytesPerSecond,
                        header.Alignment,header.Bits,0};
    result = client->Initialize(AUDCLNT_SHAREMODE_SHARED,
        AUDCLNT_STREAMFLAGS_LOOPBACK | AUDCLNT_STREAMFLAGS_AUTOCONVERTPCM, 0, 0, &format, nullptr);
    if (FAILED(result)) return result;
    ComPtr<IAudioCaptureClient> packets;
    result = client->GetService(IID_PPV_ARGS(&packets));
    if (FAILED(result)) return result;
    std::ofstream wave(path, std::ios::binary);
    if (!wave) return E_FAIL;
    wave.write(reinterpret_cast<const char*>(&header), sizeof(header));
    result = client->Start();
    if (FAILED(result)) return result;
    std::cout << "active" << std::endl;
    std::vector<char> silence;
    while (WaitForSingleObject(target, 10) == WAIT_TIMEOUT && GetTickCount64() - start < 125000)
    {
        UINT32 frames = 0;
        while (SUCCEEDED(result = packets->GetNextPacketSize(&frames)) && frames > 0)
        {
            BYTE* audio = nullptr;
            DWORD flags = 0;
            result = packets->GetBuffer(&audio, &frames, &flags, nullptr, nullptr);
            if (FAILED(result)) break;
            const auto bytes = frames * header.Alignment;
            if (flags & AUDCLNT_BUFFERFLAGS_SILENT)
            {
                silence.assign(bytes, 0);
                wave.write(silence.data(), bytes);
            }
            else wave.write(reinterpret_cast<const char*>(audio), bytes);
            header.DataLength += bytes;
            result = packets->ReleaseBuffer(frames);
            if (FAILED(result) || !wave) break;
        }
        if (FAILED(result) || !wave) break;
    }
    client->Stop();
    header.Length += header.DataLength;
    wave.seekp(0);
    wave.write(reinterpret_cast<const char*>(&header), sizeof(header));
    return SUCCEEDED(result) && wave && header.DataLength > 0 ? S_OK : E_FAIL;
}

int wmain(int argc, wchar_t** argv)
{
    if (argc != 3 || FAILED(CoInitializeEx(nullptr, COINIT_MULTITHREADED))) return 2;
    const HRESULT result = Capture(wcstoul(argv[1], nullptr, 10), argv[2]);
    CoUninitialize();
    if (FAILED(result)) std::cerr << "Core Audio failure " << std::hex << result << '\n';
    return FAILED(result) ? 1 : 0;
}
