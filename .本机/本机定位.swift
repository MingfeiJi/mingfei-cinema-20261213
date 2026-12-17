import Foundation
let p=URL(fileURLWithPath:CommandLine.arguments[1])
let fm=FileManager.default
print(fm.isUbiquitousItem(at:p))
do{
 let rs=try p.resourceValues(forKeys:[.isUbiquitousItemKey,.ubiquitousItemDownloadingStatusKey,.ubiquitousItemIsDownloadingKey,.ubiquitousItemDownloadRequestedKey,.ubiquitousItemDownloadingErrorKey])
 print(rs.allValues)
 try fm.startDownloadingUbiquitousItem(at:p);print("已请求")
}catch{print(error.localizedDescription)}
