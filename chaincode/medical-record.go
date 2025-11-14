package main

import (
	"encoding/json"
	"fmt"
	"time"

	"github.com/hyperledger/fabric-contract-api-go/contractapi"
)

// MedicalRecordContract 医疗记录智能合约
type MedicalRecordContract struct {
	contractapi.Contract
}

// MedicalRecord 医疗记录结构 (基于 MIMIC-IV 数据模型)
type MedicalRecord struct {
	RecordID      string    `json:"recordId"`      // 记录ID
	PatientID     string    `json:"patientId"`     // 患者ID (对应 MIMIC subject_id)
	HadmID        string    `json:"hadmId"`        // 住院ID (对应 MIMIC hadm_id)
	RecordType    string    `json:"recordType"`    // 记录类型: admission/diagnosis/labtest/prescription
	Timestamp     time.Time `json:"timestamp"`     // 时间戳
	Data          string    `json:"data"`          // 加密后的医疗数据(JSON格式)
	DataHash      string    `json:"dataHash"`      // 数据哈希值
	IPFSHash      string    `json:"ipfsHash"`      // IPFS存储哈希(可选,用于大文件)
	OwnerOrg      string    `json:"ownerOrg"`      // 所属组织
	CreatedBy     string    `json:"createdBy"`     // 创建者
	CreatedAt     time.Time `json:"createdAt"`     // 创建时间
	UpdatedAt     time.Time `json:"updatedAt"`     // 更新时间
	AccessControl string    `json:"accessControl"` // 访问控制策略(CP-ABE policy)
}

// AccessLog 访问日志
type AccessLog struct {
	LogID      string    `json:"logId"`
	RecordID   string    `json:"recordId"`
	AccessedBy string    `json:"accessedBy"`
	AccessOrg  string    `json:"accessOrg"`
	AccessTime time.Time `json:"accessTime"`
	Action     string    `json:"action"` // read/update/delete
	Success    bool      `json:"success"`
}

// QueryResult 查询结果结构
type QueryResult struct {
	Key    string         `json:"key"`
	Record *MedicalRecord `json:"record"`
}

// InitLedger 初始化账本(可选)
func (c *MedicalRecordContract) InitLedger(ctx contractapi.TransactionContextInterface) error {
	fmt.Println("Medical Record Chaincode Initialized")
	return nil
}

// CreateRecord 创建医疗记录
func (c *MedicalRecordContract) CreateRecord(
	ctx contractapi.TransactionContextInterface,
	recordID string,
	patientID string,
	hadmID string,
	recordType string,
	timestampStr string,
	data string,
	dataHash string,
	ipfsHash string,
	accessControl string,
) error {
	// 检查记录是否已存在
	exists, err := c.RecordExists(ctx, recordID)
	if err != nil {
		return err
	}
	if exists {
		return fmt.Errorf("record %s already exists", recordID)
	}

	// 获取调用者信息
	clientID, err := ctx.GetClientIdentity().GetID()
	if err != nil {
		return fmt.Errorf("failed to get client identity: %v", err)
	}

	mspID, err := ctx.GetClientIdentity().GetMSPID()
	if err != nil {
		return fmt.Errorf("failed to get MSP ID: %v", err)
	}

	// 解析时间戳
	var timestamp time.Time
	if timestampStr != "" {
		timestamp, err = time.Parse(time.RFC3339, timestampStr)
		if err != nil {
			return fmt.Errorf("invalid timestamp format: %v", err)
		}
	} else {
		// 使用交易时间戳(确定性)
		txTimestamp, err := ctx.GetStub().GetTxTimestamp()
		if err != nil {
			return fmt.Errorf("failed to get transaction timestamp: %v", err)
		}
		timestamp = time.Unix(txTimestamp.Seconds, int64(txTimestamp.Nanos))
	}

	// 创建记录
	record := MedicalRecord{
		RecordID:      recordID,
		PatientID:     patientID,
		HadmID:        hadmID,
		RecordType:    recordType,
		Timestamp:     timestamp,
		Data:          data,
		DataHash:      dataHash,
		IPFSHash:      ipfsHash,
		OwnerOrg:      mspID,
		CreatedBy:     clientID,
		CreatedAt:     timestamp,
		UpdatedAt:     timestamp,
		AccessControl: accessControl,
	}

	recordJSON, err := json.Marshal(record)
	if err != nil {
		return err
	}

	// 记录访问日志
	c.logAccess(ctx, recordID, "create", true)

	return ctx.GetStub().PutState(recordID, recordJSON)
}

// GetRecord 获取医疗记录
func (c *MedicalRecordContract) GetRecord(
	ctx contractapi.TransactionContextInterface,
	recordID string,
) (*MedicalRecord, error) {
	recordJSON, err := ctx.GetStub().GetState(recordID)
	if err != nil {
		return nil, fmt.Errorf("failed to read record %s: %v", recordID, err)
	}
	if recordJSON == nil {
		return nil, fmt.Errorf("record %s does not exist", recordID)
	}

	var record MedicalRecord
	err = json.Unmarshal(recordJSON, &record)
	if err != nil {
		return nil, err
	}

	// 记录访问日志
	c.logAccess(ctx, recordID, "read", true)

	return &record, nil
}

// UpdateRecord 更新医疗记录
func (c *MedicalRecordContract) UpdateRecord(
	ctx contractapi.TransactionContextInterface,
	recordID string,
	data string,
	dataHash string,
	ipfsHash string,
) error {
	record, err := c.GetRecord(ctx, recordID)
	if err != nil {
		return err
	}

	// 使用交易时间戳(确定性)
	txTimestamp, err := ctx.GetStub().GetTxTimestamp()
	if err != nil {
		return fmt.Errorf("failed to get transaction timestamp: %v", err)
	}
	updatedAt := time.Unix(txTimestamp.Seconds, int64(txTimestamp.Nanos))

	// 更新字段
	record.Data = data
	record.DataHash = dataHash
	record.IPFSHash = ipfsHash
	record.UpdatedAt = updatedAt

	recordJSON, err := json.Marshal(record)
	if err != nil {
		return err
	}

	// 记录访问日志
	c.logAccess(ctx, recordID, "update", true)

	return ctx.GetStub().PutState(recordID, recordJSON)
}

// DeleteRecord 删除医疗记录
func (c *MedicalRecordContract) DeleteRecord(
	ctx contractapi.TransactionContextInterface,
	recordID string,
) error {
	exists, err := c.RecordExists(ctx, recordID)
	if err != nil {
		return err
	}
	if !exists {
		return fmt.Errorf("record %s does not exist", recordID)
	}

	// 记录访问日志
	c.logAccess(ctx, recordID, "delete", true)

	return ctx.GetStub().DelState(recordID)
}

// RecordExists 检查记录是否存在
func (c *MedicalRecordContract) RecordExists(
	ctx contractapi.TransactionContextInterface,
	recordID string,
) (bool, error) {
	recordJSON, err := ctx.GetStub().GetState(recordID)
	if err != nil {
		return false, fmt.Errorf("failed to read from world state: %v", err)
	}

	return recordJSON != nil, nil
}

// QueryRecordsByPatient 根据患者ID查询所有记录
func (c *MedicalRecordContract) QueryRecordsByPatient(
	ctx contractapi.TransactionContextInterface,
	patientID string,
) ([]*MedicalRecord, error) {
	queryString := fmt.Sprintf(`{"selector":{"patientId":"%s"}}`, patientID)
	return c.getQueryResultForQueryString(ctx, queryString)
}

// QueryRecordsByType 根据记录类型查询
func (c *MedicalRecordContract) QueryRecordsByType(
	ctx contractapi.TransactionContextInterface,
	recordType string,
) ([]*MedicalRecord, error) {
	queryString := fmt.Sprintf(`{"selector":{"recordType":"%s"}}`, recordType)
	return c.getQueryResultForQueryString(ctx, queryString)
}

// QueryRecordsByHadm 根据住院ID查询记录
func (c *MedicalRecordContract) QueryRecordsByHadm(
	ctx contractapi.TransactionContextInterface,
	hadmID string,
) ([]*MedicalRecord, error) {
	queryString := fmt.Sprintf(`{"selector":{"hadmId":"%s"}}`, hadmID)
	return c.getQueryResultForQueryString(ctx, queryString)
}

// QueryRecordsByDateRange 根据时间范围查询
func (c *MedicalRecordContract) QueryRecordsByDateRange(
	ctx contractapi.TransactionContextInterface,
	startDate string,
	endDate string,
) ([]*MedicalRecord, error) {
	queryString := fmt.Sprintf(`{
		"selector": {
			"timestamp": {
				"$gte": "%s",
				"$lte": "%s"
			}
		}
	}`, startDate, endDate)
	return c.getQueryResultForQueryString(ctx, queryString)
}

// GetAllRecords 获取所有记录(慎用,仅用于测试)
func (c *MedicalRecordContract) GetAllRecords(
	ctx contractapi.TransactionContextInterface,
) ([]*MedicalRecord, error) {
	resultsIterator, err := ctx.GetStub().GetStateByRange("", "")
	if err != nil {
		return nil, err
	}
	defer resultsIterator.Close()

	var records []*MedicalRecord
	for resultsIterator.HasNext() {
		queryResponse, err := resultsIterator.Next()
		if err != nil {
			return nil, err
		}

		var record MedicalRecord
		err = json.Unmarshal(queryResponse.Value, &record)
		if err != nil {
			return nil, err
		}
		records = append(records, &record)
	}

	return records, nil
}

// GetRecordHistory 获取记录的历史变更
func (c *MedicalRecordContract) GetRecordHistory(
	ctx contractapi.TransactionContextInterface,
	recordID string,
) ([]map[string]interface{}, error) {
	resultsIterator, err := ctx.GetStub().GetHistoryForKey(recordID)
	if err != nil {
		return nil, err
	}
	defer resultsIterator.Close()

	var history []map[string]interface{}
	for resultsIterator.HasNext() {
		response, err := resultsIterator.Next()
		if err != nil {
			return nil, err
		}

		var record MedicalRecord
		if len(response.Value) > 0 {
			err = json.Unmarshal(response.Value, &record)
			if err != nil {
				return nil, err
			}
		}

		historyEntry := map[string]interface{}{
			"txId":      response.TxId,
			"timestamp": response.Timestamp,
			"isDelete":  response.IsDelete,
			"record":    record,
		}
		history = append(history, historyEntry)
	}

	return history, nil
}

// logAccess 记录访问日志(私有方法)
func (c *MedicalRecordContract) logAccess(
	ctx contractapi.TransactionContextInterface,
	recordID string,
	action string,
	success bool,
) error {
	clientID, _ := ctx.GetClientIdentity().GetID()
	mspID, _ := ctx.GetClientIdentity().GetMSPID()

	// 使用交易时间戳(确定性)
	txTimestamp, err := ctx.GetStub().GetTxTimestamp()
	if err != nil {
		return fmt.Errorf("failed to get transaction timestamp: %v", err)
	}
	accessTime := time.Unix(txTimestamp.Seconds, int64(txTimestamp.Nanos))

	logID := fmt.Sprintf("LOG_%s_%d", recordID, accessTime.UnixNano())
	accessLog := AccessLog{
		LogID:      logID,
		RecordID:   recordID,
		AccessedBy: clientID,
		AccessOrg:  mspID,
		AccessTime: accessTime,
		Action:     action,
		Success:    success,
	}

	logJSON, err := json.Marshal(accessLog)
	if err != nil {
		return err
	}

	return ctx.GetStub().PutState(logID, logJSON)
}

// getQueryResultForQueryString 执行富查询(私有方法)
func (c *MedicalRecordContract) getQueryResultForQueryString(
	ctx contractapi.TransactionContextInterface,
	queryString string,
) ([]*MedicalRecord, error) {
	resultsIterator, err := ctx.GetStub().GetQueryResult(queryString)
	if err != nil {
		return nil, err
	}
	defer resultsIterator.Close()

	var records []*MedicalRecord
	for resultsIterator.HasNext() {
		queryResponse, err := resultsIterator.Next()
		if err != nil {
			return nil, err
		}

		var record MedicalRecord
		err = json.Unmarshal(queryResponse.Value, &record)
		if err != nil {
			return nil, err
		}
		records = append(records, &record)
	}

	return records, nil
}

func main() {
	chaincode, err := contractapi.NewChaincode(&MedicalRecordContract{})
	if err != nil {
		fmt.Printf("Error creating medical record chaincode: %v\n", err)
		return
	}

	if err := chaincode.Start(); err != nil {
		fmt.Printf("Error starting medical record chaincode: %v\n", err)
	}
}
