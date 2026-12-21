#include "sd_file_server.h"
#include <cstdio>
#include <map>
#include "esphome/core/log.h"
#include "esphome/components/network/util.h"
#include "esphome/core/helpers.h"
#include "esphome/core/string_ref.h"

namespace esphome {
namespace sd_file_server {

// ESPHome 2026.12 replaced request->url() with url_to(buffer)
static std::string request_url(AsyncWebServerRequest *request) {
  char buf[AsyncWebServerRequest::URL_BUF_SIZE];
  StringRef url = request->url_to(buf);
  return std::string(url.c_str(), url.size());
}

static const char *TAG = "sd_file_server";

SDFileServer::SDFileServer(web_server_base::WebServerBase *base) : base_(base) {}

void SDFileServer::setup() {
  // ha_esphome: start the HTTP server; without web_server or an open captive portal nobody else does
  this->base_->init();
  this->base_->add_handler(this);
}

// Sensors belong to the main loop: refresh the card's free space once after an upload
void SDFileServer::loop() {
  if (this->upload_done_.exchange(false))
    this->sd_mmc_card_->update_sensors();
}

void SDFileServer::dump_config() {
  ESP_LOGCONFIG(TAG, "SD File Server:");
  char address_buf[network::USE_ADDRESS_BUFFER_SIZE];
  const char *address = network::get_use_address_to(address_buf);
  ESP_LOGCONFIG(TAG, "  Address: %s:%u", address, this->base_->get_port());
  ESP_LOGCONFIG(TAG, "  Url Prefix: %s", this->url_prefix_.c_str());
  ESP_LOGCONFIG(TAG, "  Root Path: %s", this->root_path_.c_str());
  ESP_LOGCONFIG(TAG, "  Deletation Enabled: %s", TRUEFALSE(this->deletion_enabled_));
  ESP_LOGCONFIG(TAG, "  Download Enabled : %s", TRUEFALSE(this->download_enabled_));
  ESP_LOGCONFIG(TAG, "  Upload Enabled : %s", TRUEFALSE(this->upload_enabled_));
}

bool SDFileServer::canHandle(AsyncWebServerRequest *request) const {
  return str_startswith(request_url(request), this->build_prefix());
}

bool SDFileServer::check_auth_(AsyncWebServerRequest *request) const {
  if (this->auth_header_ == nullptr)
    return true;
  char header[160];
  const size_t len = request->get_header_to("Authorization", header);
  if (len > 0 && len < sizeof(header) && strcmp(header, this->auth_header_) == 0)
    return true;
  return false;
}

void SDFileServer::request_auth_(AsyncWebServerRequest *request) const {
  auto *response = request->beginResponse(401, "text/plain", std::string("login required"));
  response->addHeader("WWW-Authenticate", "Basic realm=\"SD card\"");
  request->send(response);
}

void SDFileServer::handleRequest(AsyncWebServerRequest *request) {
  if (!this->check_auth_(request)) {
    this->request_auth_(request);
    return;
  }
  if (str_startswith(request_url(request), this->build_prefix())) {
    if (request->method() == HTTP_GET) {
      // ha_esphome: ESPHome's web server only accepts GET and POST, so deleting is GET ...?delete=1
      if (request->hasParam("delete")) {
        this->handle_delete(request);
        return;
      }
      this->handle_get(request);
      return;
    }
    if (request->method() == HTTP_POST) {
      // ha_esphome: ESPHome calls this after the last upload piece and expects the answer here
      if (this->upload_error_ != nullptr) {
        request->send(500, "text/plain", this->upload_error_);
      } else {
        request->send(200, "text/html", "upload success");  // ESPHome turns unknown codes like 201 into 500
      }
      this->upload_error_ = nullptr;
      return;
    }
  }
}

void SDFileServer::handleUpload(AsyncWebServerRequest *request, const std::string &filename, size_t index, uint8_t *data,
                                size_t len, bool final) {
  // checked for every piece, so a refused upload cannot append to a file either
  // (handleRequest answers afterwards, including the login prompt)
  if (!this->check_auth_(request))
    return;
  if (!this->upload_enabled_) {
    this->upload_error_ = "file upload is disabled";
    return;
  }
  std::string extracted = this->extract_path_from_url(request_url(request));
  std::string path = this->build_absolute_path(extracted);

  if (index == 0 && !this->sd_mmc_card_->is_directory(path)) {
    this->upload_error_ = "invalid upload folder";
    return;
  }
  // ha_esphome: keep the file open for the whole upload and write through a large buffer.
  // The original opened, appended and closed the file for every piece of a few KB (very slow).
  // ESPHome first calls with index 0 and no data (start), then the first data also has index 0
  if (index == 0 && (len == 0 || this->upload_file_ == nullptr)) {
    if (this->upload_file_ != nullptr)
      fclose(this->upload_file_);  // an earlier upload that was cut off
    std::string absolute = "/sdcard" + Path::join(path, std::string(filename.c_str()));
    ESP_LOGD(TAG, "Uploading %s", absolute.c_str());
    this->upload_error_ = nullptr;
    this->upload_file_ = fopen(absolute.c_str(), "wb");
    if (this->upload_file_ == nullptr) {
      this->upload_error_ = "cannot create file";
      return;
    }
    static char write_buffer[32 * 1024];  // one upload at a time
    setvbuf(this->upload_file_, write_buffer, _IOFBF, sizeof(write_buffer));
  }
  if (this->upload_file_ == nullptr)
    return;
  if (len > 0 && fwrite(data, 1, len, this->upload_file_) != len) {
    fclose(this->upload_file_);
    this->upload_file_ = nullptr;
    this->upload_error_ = "write failed (card full?)";
    return;
  }
  if (final) {
    fclose(this->upload_file_);
    this->upload_file_ = nullptr;
    ESP_LOGD(TAG, "Upload done: %u bytes", (unsigned) (index + len));
    this->upload_done_.store(true);
  }
}

void SDFileServer::set_url_prefix(std::string const &prefix) { this->url_prefix_ = prefix; }

void SDFileServer::set_root_path(std::string const &path) { this->root_path_ = path; }

void SDFileServer::set_sd_mmc_card(sd_mmc_card::SdMmc *card) { this->sd_mmc_card_ = card; }

void SDFileServer::set_deletion_enabled(bool allow) { this->deletion_enabled_ = allow; }

void SDFileServer::set_download_enabled(bool allow) { this->download_enabled_ = allow; }

void SDFileServer::set_upload_enabled(bool allow) { this->upload_enabled_ = allow; }

void SDFileServer::handle_get(AsyncWebServerRequest *request) const {
  std::string extracted = this->extract_path_from_url(request_url(request));
  std::string path = this->build_absolute_path(extracted);

  if (!this->sd_mmc_card_->is_directory(path)) {
    handle_download(request, path);
    return;
  }

  handle_index(request, path);
}

void SDFileServer::write_row(AsyncResponseStream *response, sd_mmc_card::FileInfo const &info) const {
  std::string uri = "/" + Path::join(this->url_prefix_, Path::remove_root_path(info.path, this->root_path_));
  std::string file_name = Path::file_name(info.path);
  response->print("<tr><td>");
  if (info.is_directory) {
    response->print("<a href=\"");
    response->print(uri.c_str());
    response->print("\">");
    response->print(file_name.c_str());
    response->print("</a>");
  } else {
    response->print(file_name.c_str());
  }
  response->print("</td><td>");

  if (info.is_directory) {
    response->print("Folder");
  } else {
    response->print("<span class=\"file-type\">");
    response->print(Path::file_type(file_name).c_str());
    response->print("</span>");
  }
  response->print("</td><td>");
  if (!info.is_directory) {
    response->print(sd_mmc_card::format_size(info.size).c_str());
  }
  response->print("</td><td><div class=\"file-actions\">");
  if (!info.is_directory) {
    if (this->download_enabled_) {
      response->print("<button onClick=\"download_file('");
      response->print(uri.c_str());
      response->print("','");
      response->print(file_name.c_str());
      response->print("')\">Download</button>");
    }
    if (this->deletion_enabled_) {
      response->print("<button onClick=\"delete_file('");
      response->print(uri.c_str());
      response->print("')\">Delete</button>");
    }
  }
  response->print("<div></td></tr>");
}

void SDFileServer::handle_index(AsyncWebServerRequest *request, std::string const &path) const {
  AsyncResponseStream *response = request->beginResponseStream("text/html");
  response->print(R"(
  <!DOCTYPE html>
  <html lang="en">
  <head>
    <meta charset=UTF-8>
    <meta name=viewport content="width=device-width, initial-scale=1,user-scalable=no">
    <title>SD Card Files</title>
    <style>
    body {
      font-family: 'Segoe UI', system-ui, sans-serif;
      margin: 0;
      padding: 2rem;
      background: #f5f5f7;
      color: #1d1d1f;
    }
    h1 {
      color: #0066cc;
      margin-bottom: 1.5rem;
      display: flex;
      align-items: center;
      gap: 1rem;
    }
    .container {
      max-width: 1200px;
      margin: 0 auto;
      background: white;
      border-radius: 12px;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
      padding: 2rem;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 1.5rem;
    }
    th, td {
      padding: 12px;
      text-align: left;
      border-bottom: 1px solid #e0e0e0;
    }
    th {
      background: #f8f9fa;
      font-weight: 500;
    }
    .file-actions {
      display: flex;
      gap: 8px;
    }
    button {
      padding: 6px 12px;
      border: none;
      border-radius: 6px;
      background: #0066cc;
      color: white;
      cursor: pointer;
      transition: background 0.2s;
    }
    button:hover {
      background: #0052a3;
    }
    .upload-form {
      margin-bottom: 2rem;
      padding: 1rem;
      background: #f8f9fa;
      border-radius: 8px;
    }
    .upload-form input[type="file"] {
      margin-right: 1rem;
    }
    .breadcrumb {
      margin-bottom: 1.5rem;
      font-size: 0.9rem;
      color: #666;
    }
    .breadcrumb a {
      color: #0066cc;
      text-decoration: none;
    }
    .breadcrumb a:hover {
      text-decoration: underline;
    }
    .breadcrumb a:not(:last-child)::after {
      display: inline-block;
      margin: 0 .25rem;
      content: ">";
    }
    .folder {
      color: #0066cc;
      font-weight: 500;
    }
    .file-type {
      color: #666;
      font-size: 0.9rem;
    }
    .folder-icon {
      width: 20px;
      height: 20px;
      margin-right: 8px;
      vertical-align: middle;
    }
    .header-actions {
      display: flex;
      align-items: center;
      gap: 1rem;
    }
    .header-actions button {
      background: #4CAF50;
    }
    .header-actions button:hover {
      background: #45a049;
    }
  </style>
  </head>
  <body>
  <div class="container">
    <div class="header-actions">
      <h1>SD Card Files</h1>
    </div>
    <div class="breadcrumb">
      <a href="/">Home</a>)");

  std::string current_path = "/";
  std::string relative_path = Path::join(this->url_prefix_, Path::remove_root_path(path, this->root_path_));
  std::vector<std::string> parts = Path::split_path(relative_path);
  for (std::string const &part : parts) {
    if (!part.empty()) {
      current_path = Path::join(current_path, part);
      response->print("<a href=\"");
      response->print(current_path.c_str());
      response->print("\">");
      response->print(part.c_str());
      response->print("</a>");
    }
  }
  response->print("</div>");

  if (this->upload_enabled_)
    // ha_esphome: upload with a progress bar (the browser reports the progress, the device does nothing extra)
    response->print("<div class=\"upload-form\"><form onsubmit=\"return upload_file(this)\">"
                      "<input type=\"file\" name=\"file\"><input type=\"submit\" value=\"upload\">"
                      "<progress id=\"up_bar\" max=\"100\" value=\"0\" style=\"display:none;width:40%\"></progress>"
                      " <span id=\"up_text\"></span></form></div>");

  response->print("<table><thead><tr>"
                    "<th>Name</th>"
                    "<th>Type</th>"
                    "<th>Size</th>"
                    "<th>Actions</th>"
                    "</tr></thead><tbody>");

  auto entries = this->sd_mmc_card_->list_directory_file_info(path, 0);
  for (auto const &entry : entries)
    write_row(response, entry);

  response->print("</tbody></table>"
                    "<script>"
                    "function delete_file(path) {"
                    "if (!confirm('Delete ' + decodeURIComponent(path.split('/').pop()) + '?')) return;"
                    "fetch(path + '?delete=1').then(r => { if (r.ok) location.reload(); else alert('Delete failed: ' + r.status); });}"
                    "function upload_file(form) {"
                    "const f = form.file.files[0]; if (!f) return false;"
                    "const bar = document.getElementById('up_bar'), txt = document.getElementById('up_text');"
                    "const data = new FormData(); data.append('file', f);"
                    "const x = new XMLHttpRequest(); x.open('POST', location.pathname);"
                    "const t0 = Date.now(); bar.style.display = 'inline-block';"
                    "x.upload.onprogress = e => { if (!e.lengthComputable) return;"
                    "const p = e.loaded / e.total * 100, s = (Date.now() - t0) / 1000;"
                    "bar.value = p; txt.textContent = p.toFixed(0) + ' %  (' + (e.loaded / 1048576).toFixed(1) + ' / '"
                    " + (e.total / 1048576).toFixed(1) + ' MB, ' + (s > 0 ? (e.loaded / 1024 / s).toFixed(0) : 0) + ' KB/s)'; };"
                    "x.onload = () => { txt.textContent = x.status < 300 ? 'fertig' : 'Fehler ' + x.status;"
                    "if (x.status < 300) setTimeout(() => location.reload(), 800); };"
                    "x.onerror = () => { txt.textContent = 'Verbindung abgebrochen'; };"
                    "x.send(data); return false; }"
                    "function download_file(path, filename) {"
                    "fetch(path).then(response => response.blob())"
                    ".then(blob => {"
                    "const link = document.createElement('a');"
                    "link.href = URL.createObjectURL(blob);"
                    "link.download = filename;"
                    "link.click();"
                    "}).catch(console.error);"
                    "} "
                    "</script>"
                    "</body></html>");

  request->send(response);
}

void SDFileServer::handle_download(AsyncWebServerRequest *request, std::string const &path) const {
  if (!this->download_enabled_) {
    request->send(401, "application/json", "{ \"error\": \"file download is disabled\" }");
    return;
  }

#ifdef USE_ESP_IDF
  // ha_esphome: send the file in pieces; reading it whole (read_file) runs out of RAM for videos
  std::string absolute = "/sdcard" + path;  // mount point of sd_mmc_card
  FILE *file = fopen(absolute.c_str(), "rb");
  if (file == nullptr) {
    request->send(404, "application/json", "{ \"error\": \"failed to read file\" }");
    return;
  }
  httpd_req_t *req = *request;
  const std::string mime = Path::mime_type(path);
  httpd_resp_set_type(req, mime.c_str());
  static char chunk[4096];  // the web server handles one request at a time
  size_t len;
  while ((len = fread(chunk, 1, sizeof(chunk), file)) > 0) {
    if (httpd_resp_send_chunk(req, chunk, len) != ESP_OK)
      break;
  }
  fclose(file);
  httpd_resp_send_chunk(req, nullptr, 0);
  return;
#else
  auto file = this->sd_mmc_card_->read_file(path);
  if (file.size() == 0) {
    request->send(401, "application/json", "{ \"error\": \"failed to read file\" }");
    return;
  }
  auto *response = request->beginResponseStream(Path::mime_type(path).c_str());
  response->print(std::string(file.begin(), file.end()).c_str());
  request->send(response);
#endif
}

void SDFileServer::handle_delete(AsyncWebServerRequest *request) {
  if (!this->deletion_enabled_) {
    request->send(401, "application/json", "{ \"error\": \"file deletion is disabled\" }");
    return;
  }
  std::string extracted = this->extract_path_from_url(request_url(request));
  std::string path = this->build_absolute_path(extracted);
  if (this->sd_mmc_card_->is_directory(path)) {
    request->send(401, "application/json", "{ \"error\": \"cannot delete a directory\" }");
    return;
  }
  if (this->sd_mmc_card_->delete_file(path)) {
    request->send(204, "application/json", "{}");
    return;
  }
  request->send(401, "application/json", "{ \"error\": \"failed to delete file\" }");
}

std::string SDFileServer::build_prefix() const {
  if (this->url_prefix_.length() == 0 || this->url_prefix_.at(0) != '/')
    return "/" + this->url_prefix_;
  return this->url_prefix_;
}

std::string SDFileServer::extract_path_from_url(std::string const &url) const {
  std::string prefix = this->build_prefix();
  return url.substr(prefix.size(), url.size() - prefix.size());
}

std::string SDFileServer::build_absolute_path(std::string relative_path) const {
  if (relative_path.size() == 0)
    return this->root_path_;

  std::string absolute = Path::join(this->root_path_, relative_path);
  return absolute;
}

std::string Path::file_name(std::string const &path) {
  size_t pos = path.rfind(Path::separator);
  if (pos != std::string::npos) {
    return path.substr(pos + 1);
  }
  return "";
}

bool Path::is_absolute(std::string const &path) { return path.size() && path[0] == separator; }

bool Path::trailing_slash(std::string const &path) { return path.size() && path[path.length() - 1] == separator; }

std::string Path::join(std::string const &first, std::string const &second) {
  std::string result = first;
  if (!trailing_slash(first) && !is_absolute(second)) {
    result.push_back(separator);
  }
  if (trailing_slash(first) && is_absolute(second)) {
    result.pop_back();
  }
  result.append(second);
  return result;
}

std::string Path::remove_root_path(std::string path, std::string const &root) {
  if (!str_startswith(path, root))
    return path;
  if (path.size() == root.size() || path.size() < 2)
    return "/";
  return path.erase(0, root.size());
}

std::vector<std::string> Path::split_path(std::string path) {
  std::vector<std::string> parts;
  size_t pos = 0;
  while ((pos = path.find('/')) != std::string::npos) {
    std::string part = path.substr(0, pos);
    if (!part.empty()) {
      parts.push_back(part);
    }
    path.erase(0, pos + 1);
  }
  parts.push_back(path);
  return parts;
}

std::string Path::extension(std::string const &file) {
  size_t pos = file.find_last_of('.');
  if (pos == std::string::npos)
    return "";
  return file.substr(pos + 1);
}

std::string Path::file_type(std::string const &file) {
  static const std::map<std::string, std::string> file_types = {
      {"mp3", "Audio (MP3)"},   {"wav", "Audio (WAV)"}, {"png", "Image (PNG)"},   {"jpg", "Image (JPG)"},
      {"jpeg", "Image (JPEG)"}, {"bmp", "Image (BMP)"}, {"txt", "Text (TXT)"},    {"log", "Text (LOG)"},
      {"csv", "Text (CSV)"},    {"html", "Web (HTML)"}, {"css", "Web (CSS)"},     {"js", "Web (JS)"},
      {"json", "Data (JSON)"},  {"xml", "Data (XML)"},  {"zip", "Archive (ZIP)"}, {"gz", "Archive (GZ)"},
      {"tar", "Archive (TAR)"}, {"mp4", "Video (MP4)"}, {"avi", "Video (AVI)"},   {"webm", "Video (WEBM)"}};

  std::string ext = Path::extension(file);
  if (ext.empty())
    return "File";

  std::transform(ext.begin(), ext.end(), ext.begin(), [](unsigned char c) { return std::tolower(c); });
  auto it = file_types.find(ext);
  if (it != file_types.end())
    return it->second;
  return "File (" + ext + ")";
}

std::string Path::mime_type(std::string const &file) {
  static const std::map<std::string, std::string> file_types = {
      {"mp3", "audio/mpeg"},        {"wav", "audio/vnd.wav"},   {"png", "image/png"},       {"jpg", "image/jpeg"},
      {"jpeg", "image/jpeg"},       {"bmp", "image/bmp"},       {"txt", "text/plain"},      {"log", "text/plain"},
      {"csv", "text/csv"},          {"html", "text/html"},      {"css", "text/css"},        {"js", "text/javascript"},
      {"json", "application/json"}, {"xml", "application/xml"}, {"zip", "application/zip"}, {"gz", "application/gzip"},
      {"tar", "application/x-tar"}, {"mp4", "video/mp4"},       {"avi", "video/x-msvideo"}, {"webm", "video/webm"}};

  std::string ext = Path::extension(file);
  ESP_LOGD(TAG, "ext : %s", ext.c_str());
  if (!ext.empty()) {
    std::transform(ext.begin(), ext.end(), ext.begin(), [](unsigned char c) { return std::tolower(c); });
    auto it = file_types.find(ext);
    if (it != file_types.end())
      return it->second;
  }
  return "application/octet-stream";
}

}  // namespace sd_file_server
}  // namespace esphome